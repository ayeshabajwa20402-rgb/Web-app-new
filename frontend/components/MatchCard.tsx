"use client";

import type { Match } from "../app/types";

function stars(rating: number | null): string {
  if (!rating) return "";
  const full = Math.round(rating);
  return "★".repeat(full) + "☆".repeat(5 - full);
}

export default function MatchCard({ match }: { match: Match }) {
  const img = match.thumbnail || match.image;
  return (
    <div className="match-card">
      {img ? (
        // eslint-disable-next-line @next/next/no-img-element
        <img src={img} alt={match.title} loading="lazy" />
      ) : (
        <div className="match-thumb" />
      )}
      <div className="match-body">
        <span className="match-source">{match.source}</span>
        <span className="match-title">{match.title}</span>
        {match.price?.value ? (
          <span className="match-price">
            {match.price.value}
            {match.in_stock === false && (
              <span className="stock-out">· out of stock</span>
            )}
            {match.condition && (
              <span className="stock-out">· {match.condition}</span>
            )}
          </span>
        ) : (
          <span className="match-rating">Price not listed</span>
        )}
        {match.rating ? (
          <span className="match-rating">
            <span className="stars">{stars(match.rating)}</span>{" "}
            {match.rating.toFixed(1)}
            {match.reviews ? ` (${match.reviews.toLocaleString()} reviews)` : ""}
          </span>
        ) : null}
        <a
          className="match-buy"
          href={match.link}
          target="_blank"
          rel="noopener noreferrer"
        >
          Buy at {match.source || "store"} →
        </a>
      </div>
    </div>
  );
}
