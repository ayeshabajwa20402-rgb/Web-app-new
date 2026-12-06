from pydantic import BaseModel, Field


class Price(BaseModel):
    value: str | None = None
    extracted_value: float | None = None
    currency: str | None = None


class Match(BaseModel):
    title: str = ""
    source: str = ""
    link: str = ""
    thumbnail: str | None = None
    image: str | None = None
    price: Price | None = None
    rating: float | None = None
    reviews: int | None = None
    in_stock: bool | None = None
    condition: str | None = None
    score: float = 0.0


class ItemResult(BaseModel):
    item_id: str
    type: str
    description: str = ""
    crop: str | None = None
    matches: list[Match] = Field(default_factory=list)
    demo: bool = False
    error: str | None = None


class AnalyzeResponse(BaseModel):
    outfit_id: str
    items: list[ItemResult]
    demo: bool = False


class SearchRequest(BaseModel):
    outfit_id: str
    item_id: str | None = None
    top_n: int = 8
    country: str | None = None


class SearchResponse(BaseModel):
    outfit_id: str
    items: list[ItemResult]
    demo: bool = False
