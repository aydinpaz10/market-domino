import type { IndexCo } from "./types";

const norm = (s: string) => s.toLowerCase().replace(/&/g, " and ").replace(/[’'.]/g, "").replace(/[^a-z0-9 ]+/g, " ").replace(/\s+/g, " ").trim();
const evidence = (c: IndexCo) => c.d + c.c + c.dd + c.dc;

/**
 * Rank order: (1) exact ticker, exact company name or exact alias, (2) ticker prefix / name starts with the query, (3) a word in the name starts with it,
 * (4) contains. Within a tier, more evidence ranks higher, so "ford" finds Ford before any company whose ticker happens to be FORD.
 * Only companies with at least one verified or documented relationship are in the index, so every result has evidence behind it.
 */
export function searchCompanies(all: IndexCo[], q: string, limit = 8): IndexCo[] {
  const n = norm(q);
  const weight = (c: IndexCo) => Math.min(evidence(c), 60) + (c.d > 0 ? 5 : 0);
  if (!n) return [...all].sort((a, b) => weight(b) - weight(a)).slice(0, limit);
  const scored: [number, IndexCo][] = [];
  for (const c of all) {
    const t = c.t.toLowerCase(), name = norm(c.n), legal = norm(c.l); let tier = 0;
    if (t === n || name === n || legal === n || (c.a ?? []).includes(n)) tier = 1000;
    else if ((t.startsWith(n) && n.length >= 2) || name.startsWith(n) || legal.startsWith(n) || (c.a ?? []).some((a) => a.startsWith(n) && n.length >= 3)) tier = 700;
    else if (name.split(" ").some((w) => w.startsWith(n))) tier = 400;
    else if (name.includes(n) || legal.includes(n)) tier = 200;
    if (tier) scored.push([tier + weight(c) - (name.length - n.length) * 0.05, c]);
  }
  return scored.sort((a, b) => b[0] - a[0]).slice(0, limit).map((x) => x[1]);
}
export function matchedAlias(c: IndexCo, q: string): string | null {
  const n = norm(q); if (!n || norm(c.n).includes(n) || c.t.toLowerCase() === n) return null;
  return (c.a ?? []).find((a) => a === n || a.startsWith(n)) ?? null;
}
