import httpx

from . import config


SHOPPING_BLOCKLIST = (
    "pinterest.",
    "facebook.",
    "instagram.",
    "youtube.",
    "wikipedia.",
    "reddit.",
    "twitter.",
    "x.com",
    "tiktok.",
    "flickr.",
    "tumblr.",
    "weheartit",
    "lookastic",
    "vogue.",
    "elle.com",
    "cosmopolitan",
    "glamour.com",
    "buzzfeed",
    "amazon.jobs",
)


def _client() -> httpx.Client:
    return httpx.Client(
        base_url="https://serpapi.com",
        params={"api_key": config.SERPAPI_API_KEY},
        timeout=90,
    )


def upload_image(image_bytes: bytes, mime: str = "image/jpeg") -> str:
    with _client() as client:
        response = client.post(
            "/image",
            files={"image": ("crop.jpg", image_bytes, mime)},
        )
    response.raise_for_status()
    payload = response.json()
    if "error" in payload:
        raise RuntimeError(payload["error"])
    return payload["image_id"]


def lens_search(image_id: str, country: str | None = None) -> list[dict]:
    with _client() as client:
        response = client.get(
            "/search",
            params={
                "engine": "google_lens",
                "type": "visual_matches",
                "image_id": image_id,
                "country": country or config.LENS_COUNTRY,
                "hl": config.LENS_LANGUAGE,
            },
        )
    response.raise_for_status()
    payload = response.json()
    if "error" in payload:
        raise RuntimeError(payload["error"])
    return payload.get("visual_matches", [])


def normalize_matches(raw_matches: list[dict]) -> list[dict]:
    seen: set[str] = set()
    normalized = []
    for match in raw_matches:
        link = match.get("link") or ""
        if not link:
            continue
        lower_link = link.lower()
        if any(block in lower_link for block in SHOPPING_BLOCKLIST):
            continue
        key = link.split("?")[0] or (match.get("title", "") + match.get("source", ""))
        if key in seen:
            continue
        seen.add(key)
        price = match.get("price") or {}
        rating = match.get("rating")
        reviews = match.get("reviews")
        score = 0.0
        if price:
            score += 2.0
        if rating:
            score += float(rating)
        if reviews:
            score += min(reviews, 5000) / 1000.0
        if match.get("in_stock"):
            score += 0.5
        normalized.append(
            {
                "title": match.get("title", ""),
                "source": match.get("source", ""),
                "link": link,
                "thumbnail": match.get("thumbnail") or match.get("image"),
                "image": match.get("image"),
                "price": {
                    "value": price.get("value"),
                    "extracted_value": price.get("extracted_value"),
                    "currency": price.get("currency"),
                }
                if price
                else None,
                "rating": rating,
                "reviews": reviews,
                "in_stock": match.get("in_stock"),
                "condition": match.get("condition"),
                "score": round(score, 3),
            }
        )
    return normalized


def rank_matches(raw_matches: list[dict], top_n: int) -> list[dict]:
    normalized = normalize_matches(raw_matches)
    normalized.sort(key=lambda m: m["score"], reverse=True)
    return normalized[:top_n]
