export type Price = {
  value: string | null;
  extracted_value: number | null;
  currency: string | null;
};

export type Match = {
  title: string;
  source: string;
  link: string;
  thumbnail: string | null;
  image: string | null;
  price: Price | null;
  rating: number | null;
  reviews: number | null;
  in_stock: boolean | null;
  condition: string | null;
  score: number;
};

export type ItemResult = {
  item_id: string;
  type: string;
  description: string;
  crop: string | null;
  matches: Match[];
  demo: boolean;
  error: string | null;
};

export type AnalyzeResponse = {
  outfit_id: string;
  items: ItemResult[];
  demo: boolean;
};

export type SearchResponse = {
  outfit_id: string;
  items: ItemResult[];
  demo: boolean;
};

export type BackendConfig = {
  vision: boolean;
  lens: boolean;
  model: string | null;
};

export const API_BASE =
  process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export const TYPE_LABELS: Record<string, string> = {
  top: "Tops",
  bottom: "Bottoms",
  dress: "Dresses",
  outerwear: "Outerwear",
  shoes: "Shoes",
  accessory: "Accessories",
};
