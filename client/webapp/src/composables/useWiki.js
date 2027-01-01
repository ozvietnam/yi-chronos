// useWiki — fetch wrappers cho /api/yi-wiki/*
import { sessionToken } from "../stores/authStore.js";

const BASE = "/api/yi-wiki";
const asPlainObj = (v) => (v && typeof v === "object" && !Array.isArray(v) ? v : null);

function _authHeaders(extra = {}) {
  const h = { Accept: "application/json", ...extra };
  if (sessionToken.value) h["X-Session-Token"] = sessionToken.value;
  return h;
}

async function _get(path) {
  const r = await fetch(BASE + path, {
    headers: _authHeaders(),
    credentials: "include",
  });
  if (!r.ok) throw new Error(`${path} → HTTP ${r.status}`);
  let raw = null;
  try { raw = await r.json(); } catch { raw = null; }
  const d = asPlainObj(raw);
  if (!d || d.status !== "ok") throw new Error((typeof d?.message === "string" && d.message) || "wiki API error");
  return d;
}

export const getStats = () => _get("/stats").then(d => d.stats);
export const getLineage = () => _get("/lineage").then(d => d.tiers);
export const getAuthor = (id) => _get(`/authors/${encodeURIComponent(id)}`);
export const getConcepts = () => _get("/concepts").then(d => d.concepts);

/**
 * Lookup concept by canonical_vi. When the same Vietnamese name exists in multiple
 * schools (e.g. "Thất Sát" in Tử Vi vs Tử Bình), pass `school` to prefer one.
 * Returns null if not found.
 */
export async function getConceptByName(name, school = null) {
  if (!name) return null;
  const qs = new URLSearchParams({ name });
  if (school) qs.set("school", school);
  const r = await fetch(`${BASE}/concepts/by-name?${qs.toString()}`);
  if (!r.ok) return null;
  let raw = null;
  try { raw = await r.json(); } catch { raw = null; }
  const d = asPlainObj(raw);
  if (!d || d.status !== "ok" || !asPlainObj(d.concept)) return null;
  return d.concept;
}
export const getMethods = (authorId) =>
  _get(`/methods${authorId ? `?author_id=${encodeURIComponent(authorId)}` : ""}`).then(d => d.methods);
export const getPassages = (params = {}) => {
  const qs = new URLSearchParams(params).toString();
  return _get(`/passages${qs ? `?${qs}` : ""}`).then(d => d.passages);
};

export const TIER_COLOR = {
  0: "#fbbf24",  // gold — Master
  1: "#f87171",  // red — Teacher
  2: "#60a5fa",  // blue — Direct disciple
  3: "#d99562",  // copper — Contemporary
  4: "#34d399",  // green — Minh-Thanh
  5: "#94a3b8",  // gray — Modern
};
