import base64
import io
import json
import secrets
import uuid

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
from PIL import ImageFile

from . import config, demo, lens, vision
from .schemas import AnalyzeResponse, ItemResult, Match, Price, SearchRequest, SearchResponse

ImageFile.LOAD_TRUNCATED_IMAGES = True

app = FastAPI(title="Outfit Finder API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"] if "*" in config.ALLOWED_ORIGINS else config.ALLOWED_ORIGINS,
    allow_origin_regex=".*" if "*" in config.ALLOWED_ORIGINS else None,
    allow_methods=["*"],
    allow_headers=["*"],
)

outfits: dict[str, dict] = {}


@app.get("/api/config")
def get_config():
    return {
        "vision": config.has_vision(),
        "lens": config.has_lens(),
        "model": config.MISTRAL_MODEL if config.has_vision() else None,
    }


def _require_vision() -> None:
    if not config.has_vision():
        raise HTTPException(
            status_code=503,
            detail="MISTRAL_API_KEY is not configured on the backend.",
        )


@app.post("/api/analyze", response_model=AnalyzeResponse)
async def analyze(file: UploadFile = File(...)) -> AnalyzeResponse:
    image_bytes = await file.read()
    if len(image_bytes) > config.MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Image too large (max 10 MB).")
    try:
        Image.open(io.BytesIO(image_bytes)).verify()
    except Exception:
        raise HTTPException(status_code=400, detail="File is not a valid image.")

    if not config.has_vision():
        crops = {item["item_id"]: None for item in demo.DEMO_OUTFIT}
        outfit_id = "demo-" + secrets.token_hex(4)
        outfits[outfit_id] = {"demo": True, "crops": crops}
        items = [
            ItemResult(
                item_id=item["item_id"],
                type=item["type"],
                description=item["description"],
                demo=True,
            )
            for item in demo.DEMO_OUTFIT
        ]
        return AnalyzeResponse(outfit_id=outfit_id, items=items, demo=True)

    _require_vision()
    try:
        detected = vision.detect_items(image_bytes)
    except Exception as exc:
        raise HTTPException(status_code=502, detail=f"Vision model failed: {exc}")

    if not detected:
        raise HTTPException(
            status_code=422,
            detail="No clothing items were detected in this image. Try a clearer outfit photo.",
        )

    outfit_id = str(uuid.uuid4())
    crops: dict[str, bytes] = {}
    items = []
    for detected_item in detected:
        item_id = str(uuid.uuid4())
        crop_bytes = vision.crop_item(image_bytes, detected_item["bbox"], config.MAX_LENS_IMAGE_BYTES)
        crops[item_id] = crop_bytes
        items.append(
            ItemResult(
                item_id=item_id,
                type=detected_item["type"],
                description=detected_item["description"],
                crop="data:image/jpeg;base64," + base64.b64encode(crop_bytes).decode(),
            )
        )
    outfits[outfit_id] = {"demo": False, "crops": crops, "items": items}
    return AnalyzeResponse(outfit_id=outfit_id, items=items)


@app.post("/api/search", response_model=SearchResponse)
def search(request: SearchRequest) -> SearchResponse:
    outfit = outfits.get(request.outfit_id)
    if outfit is None:
        raise HTTPException(status_code=404, detail="Outfit not found or expired. Re-upload the image.")
    top_n = max(1, min(request.top_n, 15))

    if outfit.get("demo"):
        items = [
            ItemResult(
                item_id=item["item_id"],
                type=item["type"],
                description=item["description"],
                matches=[Match(**m) for m in item["matches"][:top_n]],
                demo=True,
            )
            for item in demo.DEMO_OUTFIT
            if request.item_id is None or item["item_id"] == request.item_id
        ]
        return SearchResponse(outfit_id=request.outfit_id, items=items, demo=True)

    if not config.has_lens():
        raise HTTPException(
            status_code=503,
            detail="SERPAPI_API_KEY is not configured on the backend.",
        )

    country = request.country or config.LENS_COUNTRY
    results: list[ItemResult] = []
    for item in outfit["items"]:
        if request.item_id is not None and item.item_id != request.item_id:
            continue
        crop_bytes = outfit["crops"].get(item.item_id)
        if crop_bytes is None:
            continue
        result = item.model_copy(update={"matches": []})
        try:
            image_id = lens.upload_image(crop_bytes)
            raw_matches = lens.lens_search(image_id, country=country)
            ranked = lens.rank_matches(raw_matches, top_n)
            result.matches = [Match(**m) for m in ranked]
        except Exception as exc:
            result.error = str(exc)[:300]
        results.append(result)
    return SearchResponse(outfit_id=request.outfit_id, items=results)
