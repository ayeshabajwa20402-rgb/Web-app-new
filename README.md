# Outfit Finder

Upload an outfit photo (e.g. a Pinterest pin) and find shoppable matches for
every piece — tops, bottoms, shoes, accessories — with prices, ratings, review
counts and buy links, ranked and sortable.

## Run it in your browser (nothing to install)

Uses GitHub Codespaces (free tier: 120 hours/month):

1. Open this repo on github.com and click the green **Code** button →
   **Codespaces** tab → **Create codespace on main**.
2. Wait ~1–2 minutes while dependencies install automatically.
3. In the terminal at the bottom, type:

   ```bash
   bash run.sh
   ```

4. A popup appears — click **Open in Browser**. The app is live in your
   browser. Full UI runs in demo mode with sample data until you add API keys.
5. For real searches: open `backend/.env` in the editor, paste your
   `MISTRAL_API_KEY` and `SERPAPI_API_KEY`, then re-run `bash run.sh`.

## Run it on your own computer

## How it works

1. **Upload** — you drop an outfit image into the web app.
2. **Detect** — a Mistral vision model identifies each garment/accessory and
   returns bounding boxes; the backend crops each piece.
3. **Visual search** — each crop is uploaded to Google Lens (via SerpApi) and
   returns visually similar shoppable results: title, store, price, rating,
   review count, stock status.
4. **Rank** — results are deduped, non-shopping pages are filtered out and
   matches are scored (price + rating + review volume + stock), then shown
   grouped by item type with sort controls.

## Stack

- `frontend/` — Next.js 14 (App Router, TypeScript), no UI framework needed
- `backend/` — FastAPI + Pillow + httpx
- External APIs — [Mistral vision](https://docs.mistral.ai) (garment detection),
  [SerpApi Google Lens](https://serpapi.com/google-lens-api) (product search)

## Setup

### 1. Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env   # then paste your keys into .env
uvicorn app.main:app --reload --port 8000
```

Get keys:

- `MISTRAL_API_KEY` — free at [console.mistral.ai](https://console.mistral.ai)
- `SERPAPI_API_KEY` — free tier (100 searches/mo) at [serpapi.com](https://serpapi.com)

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000. `NEXT_PUBLIC_API_URL` overrides the default
backend URL `http://localhost:8000` (put it in `frontend/.env.local`).

## Demo mode

Without keys configured, the app runs in demo mode: analysis returns sample
garments and search returns sample results, so you can explore the full UI.
With `MISTRAL_API_KEY` but no `SERPAPI_API_KEY`, real detection works and the
app tells you that search needs a SerpApi key.

## Notes & limits

- Exact matches only appear for recognizable branded items; for indie/vintage
  pieces you get the closest lookalikes.
- SerpApi uploads are limited to 500 KB per crop (the backend downsizes crops
  automatically) and each uploaded image expires after 10 minutes.
- Outfits are kept in backend memory for the MVP — add Postgres/Redis before
  deploying with multiple workers.
