"use client";

import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import MatchCard from "../components/MatchCard";
import {
  API_BASE,
  AnalyzeResponse,
  BackendConfig,
  ItemResult,
  SearchResponse,
  TYPE_LABELS,
} from "./types";

type Phase = "upload" | "analyzing" | "review" | "searching" | "results";

type SortKey = "best" | "price-asc" | "price-desc" | "rating";

export default function Home() {
  const [config, setConfig] = useState<BackendConfig | null>(null);
  const [phase, setPhase] = useState<Phase>("upload");
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string>("");
  const [drag, setDrag] = useState(false);
  const [error, setError] = useState("");
  const [outfit, setOutfit] = useState<AnalyzeResponse | null>(null);
  const [results, setResults] = useState<ItemResult[]>([]);
  const [resultDemo, setResultDemo] = useState(false);
  const [sort, setSort] = useState<SortKey>("best");
  const [topN, setTopN] = useState(8);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    fetch(`${API_BASE}/api/config`)
      .then((r) => r.json())
      .then(setConfig)
      .catch(() => setConfig({ vision: false, lens: false, model: null }));
  }, []);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const pickFile = useCallback((f: File | null) => {
    if (!f || !f.type.startsWith("image/")) return;
    setFile(f);
    setPreviewUrl(URL.createObjectURL(f));
    setOutfit(null);
    setResults([]);
    setError("");
  }, []);

  const analyze = async () => {
    if (!file) return;
    setPhase("analyzing");
    setError("");
    const body = new FormData();
    body.append("file", file);
    try {
      const res = await fetch(`${API_BASE}/api/analyze`, {
        method: "POST",
        body,
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Analysis failed");
      setOutfit(data);
      setPhase("review");
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Analysis failed");
      setPhase("upload");
    }
  };

  const findMatches = async () => {
    if (!outfit) return;
    setPhase("searching");
    setError("");
    try {
      const res = await fetch(`${API_BASE}/api/search`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ outfit_id: outfit.outfit_id, top_n: topN }),
      });
      const data: SearchResponse = await res.json();
      if (!res.ok) throw new Error((data as { detail?: string }).detail || "Search failed");
      setResults(data.items);
      setResultDemo(data.demo);
      setPhase("results");
    } catch (e: unknown) {
      setError(e instanceof Error ? e.message : "Search failed");
      setPhase("review");
    }
  };

  const reset = () => {
    setPhase("upload");
    setFile(null);
    setPreviewUrl("");
    setOutfit(null);
    setResults([]);
    setError("");
  };

  const grouped = useMemo(() => {
    const byType = new Map<string, ItemResult[]>();
    for (const item of results) {
      const key = item.type in TYPE_LABELS ? item.type : "accessory";
      if (!byType.has(key)) byType.set(key, []);
      byType.get(key)!.push(item);
    }
    return Array.from(byType.entries());
  }, [results]);

  const sortMatches = (matches: ItemResult["matches"]) => {
    const copy = [...matches];
    const priceOf = (m: (typeof copy)[number]) => m.price?.extracted_value;
    if (sort === "price-asc") {
      copy.sort((a, b) => (priceOf(a) ?? Infinity) - (priceOf(b) ?? Infinity));
    } else if (sort === "price-desc") {
      copy.sort((a, b) => (priceOf(b) ?? -Infinity) - (priceOf(a) ?? -Infinity));
    } else if (sort === "rating") {
      copy.sort((a, b) => (b.rating ?? 0) - (a.rating ?? 0));
    }
    return copy;
  };

  return (
    <main className="container">
      <header className="header">
        <span className="logo">Outfit Finder</span>
        <span className="tagline">Upload an outfit photo — find every piece online</span>
      </header>

      {config && (!config.vision || !config.lens) && (
        <div className="banner">
          Demo mode: backend keys missing
          {!config.vision && " — MISTRAL_API_KEY (garment detection)"}
          {!config.lens && " — SERPAPI_API_KEY (product search)"}. You can still
          explore the full flow with sample data.
        </div>
      )}

      {error && <div className="banner">{error}</div>}

      {phase === "upload" && (
        <div
          className={`dropzone ${drag ? "drag" : ""}`}
          onClick={() => inputRef.current?.click()}
          onDragOver={(e) => {
            e.preventDefault();
            setDrag(true);
          }}
          onDragLeave={() => setDrag(false)}
          onDrop={(e) => {
            e.preventDefault();
            setDrag(false);
            pickFile(e.dataTransfer.files[0]);
          }}
        >
          <h2>Drop your outfit inspo here</h2>
          <p>Pinterest screenshot, saved pin, or any outfit photo (PNG / JPG, max 10 MB)</p>
          <input
            ref={inputRef}
            type="file"
            accept="image/*"
            hidden
            onChange={(e) => pickFile(e.target.files?.[0] ?? null)}
          />
        </div>
      )}

      {file && previewUrl && phase === "upload" && (
        <div className="preview" style={{ marginTop: 20 }}>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src={previewUrl} alt="Outfit to analyze" />
          <div className="actions">
            <button className="btn" onClick={analyze}>
              Analyze outfit
            </button>
            <button className="btn ghost" onClick={() => inputRef.current?.click()}>
              Choose another image
            </button>
          </div>
        </div>
      )}

      {phase === "analyzing" && (
        <p className="status">
          <span className="spinner" />
          Detecting every piece in your outfit…
        </p>
      )}

      {phase === "searching" && (
        <p className="status">
          <span className="spinner" />
          Searching the web for the best matches…
        </p>
      )}

      {outfit && (phase === "review" || phase === "searching") && (
        <>
          <h3 className="section-title">
            Detected items
            <span className="total-pill">{outfit.items.length} items</span>
            {outfit.demo && <span className="total-pill">sample data</span>}
          </h3>
          <div className="items-grid">
            {outfit.items.map((item) => (
              <div className="item-card selected" key={item.item_id}>
                {item.crop ? (
                  // eslint-disable-next-line @next/next/no-img-element
                  <img src={item.crop} alt={item.description} />
                ) : (
                  <div className="item-thumb" />
                )}
                <div className="item-meta">
                  <span className="badge">{item.type}</span>
                  <p>{item.description}</p>
                </div>
              </div>
            ))}
          </div>
          <div className="sort-row">
            <button className="btn" onClick={findMatches}>
              Find matches online
            </button>
            <button className="btn ghost" onClick={reset}>
              Start over
            </button>
          </div>
        </>
      )}

      {phase === "results" && (
        <>
          <div className="sort-row">
            <h3 className="section-title" style={{ margin: 0 }}>
              Results
              {resultDemo && <span className="total-pill">sample data</span>}
            </h3>
            <span style={{ flex: 1 }} />
            <select value={topN} onChange={(e) => setTopN(Number(e.target.value))}>
              {[5, 8, 10].map((n) => (
                <option key={n} value={n}>
                  Top {n}
                </option>
              ))}
            </select>
            <select value={sort} onChange={(e) => setSort(e.target.value as SortKey)}>
              <option value="best">Best match</option>
              <option value="price-asc">Price: low to high</option>
              <option value="price-desc">Price: high to low</option>
              <option value="rating">Highest rated</option>
            </select>
            <button className="btn ghost small" onClick={reset}>
              New outfit
            </button>
          </div>

          {grouped.map(([type, items]) => (
            <section key={type}>
              <h3 className="section-title">{TYPE_LABELS[type] ?? type}</h3>
              {items.map((item) => (
                <div key={item.item_id}>
                  {item.description && (
                    <p className="item-meta" style={{ padding: "0 0 8px" }}>
                      <span className="badge">{item.type}</span> {item.description}
                    </p>
                  )}
                  {item.error && <p className="error-text">Search error: {item.error}</p>}
                  {item.matches.length === 0 && !item.error && (
                    <p className="status">No shoppable matches found for this piece.</p>
                  )}
                  <div className="matches" style={{ marginBottom: 18 }}>
                    {sortMatches(item.matches).map((match, i) => (
                      <MatchCard key={`${item.item_id}-${i}`} match={match} />
                    ))}
                  </div>
                </div>
              ))}
            </section>
          ))}
        </>
      )}
    </main>
  );
}
