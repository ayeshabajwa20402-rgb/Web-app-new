import os


MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "")
SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY", "")
MISTRAL_MODEL = os.getenv("MISTRAL_MODEL", "pixtral-12b-2409")

LENS_COUNTRY = os.getenv("LENS_COUNTRY", "us")
LENS_LANGUAGE = os.getenv("LENS_LANGUAGE", "en")

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_LENS_IMAGE_BYTES = 480 * 1024

ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000"
).split(",")


def has_vision() -> bool:
    return bool(MISTRAL_API_KEY)


def has_lens() -> bool:
    return bool(SERPAPI_API_KEY)
