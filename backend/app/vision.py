import base64
import io
import json
import re

import httpx
from PIL import Image
from PIL import ImageFile

from . import config

ImageFile.LOAD_TRUNCATED_IMAGES = True

DETECT_PROMPT = """You are a fashion stylist and image analyst. Look at the outfit photo and identify every distinct wearable item: tops, bottoms, dresses, outerwear, shoes, bags, jewelry and other accessories.

For each item return an object with:
- "type": one of "top", "bottom", "dress", "outerwear", "shoes", "accessory"
- "description": short description including color, material guess and style (max 12 words)
- "bbox": the item's bounding box as [x1, y1, x2, y2] with all values normalized to 0.0-1.0 relative to image width/height, [left, top, right, bottom]

Return ONLY a JSON object in exactly this shape, no markdown:
{"items": [{"type": "top", "description": "white cropped ribbed tank", "bbox": [0.30, 0.10, 0.62, 0.48]}]}

If no wearable items are found, return {"items": []}."""


def _extract_json(text: str) -> dict:
    text = text.strip()
    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*|\s*```$", "", text, flags=re.DOTALL)
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            return json.loads(match.group(0))
        raise


def detect_items(image_bytes: bytes) -> list[dict]:
    data_url = "data:image/jpeg;base64," + base64.b64encode(image_bytes).decode()
    response = httpx.post(
        "https://api.mistral.ai/v1/chat/completions",
        headers={"Authorization": f"Bearer {config.MISTRAL_API_KEY}"},
        json={
            "model": config.MISTRAL_MODEL,
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": DETECT_PROMPT},
                        {"type": "image_url", "image_url": data_url},
                    ],
                }
            ],
            "temperature": 0.1,
            "max_tokens": 1500,
        },
        timeout=60,
    )
    response.raise_for_status()
    content = response.json()["choices"][0]["message"]["content"]
    payload = _extract_json(content)
    items = []
    for raw in payload.get("items", []):
        bbox = raw.get("bbox")
        if not bbox or len(bbox) != 4:
            continue
        try:
            x1, y1, x2, y2 = (float(v) for v in bbox)
        except (TypeError, ValueError):
            continue
        if not (0 <= x1 < x2 <= 1 and 0 <= y1 < y2 <= 1):
            continue
        items.append(
            {
                "type": str(raw.get("type", "accessory")).lower(),
                "description": str(raw.get("description", ""))[:120],
                "bbox": [x1, y1, x2, y2],
            }
        )
    return items


def crop_item(image_bytes: bytes, bbox: list[float], max_bytes: int) -> bytes:
    image = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    width, height = image.size
    x1, y1, x2, y2 = bbox
    pad_x = (x2 - x1) * width * 0.04
    pad_y = (y2 - y1) * height * 0.04
    box = (
        max(0, int(x1 * width - pad_x)),
        max(0, int(y1 * height - pad_y)),
        min(width, int(x2 * width + pad_x)),
        min(height, int(y2 * height + pad_y)),
    )
    cropped = image.crop(box)
    if cropped.width > 600:
        ratio = 600 / cropped.width
        cropped = cropped.resize((600, int(cropped.height * ratio)))
    for quality in (85, 70, 55, 40):
        buffer = io.BytesIO()
        cropped.save(buffer, format="JPEG", quality=quality)
        data = buffer.getvalue()
        if len(data) <= max_bytes:
            return data
    return data
