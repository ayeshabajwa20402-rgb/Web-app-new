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

export function getApiBase(): string {
  if (process.env.NEXT_PUBLIC_API_URL) return process.env.NEXT_PUBLIC_API_URL;
  if (typeof window === "undefined") return "http://localhost:8000";
  const host = window.location.hostname;
  const codespace = host.match(/^(.+)-3000\.(.+)$/);
  if (codespace) {
    return `${window.location.protocol}//${codespace[1]}-8000.${codespace[2]}`;
  }
  return "http://localhost:8000";
}

export const API_BASE = getApiBase();

export const TYPE_LABELS: Record<string, string> = {
  top: "Tops",
  bottom: "Bottoms",
  dress: "Dresses",
  outerwear: "Outerwear",
  shoes: "Shoes",
  accessory: "Accessories",
};
