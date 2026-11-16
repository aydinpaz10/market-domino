import type { IndexCo } from "./types";

const norm = (s: string) => s.toLowerCase().replace(/&/g, " and ").replace(/[’'.]/g, "").replace(/[^a-z0-9 ]+/g, " ").replace(/\s+/g, " ").trim();
const RANK = { verified: 3, documented: 2, insufficient: 1, none_found: 0.5, not_researched: 0 } as const;

/** Find companies by ticker, full or short name, or a common alias (Google, Facebook, Coke...). Covered companies rank above empty ones on ties. */
export function searchCompanies(all: IndexCo[], q: string, limit = 8): IndexCo[] {
  const n = norm(q);
  const weight = (c: IndexCo) => RANK[c.st] * 3 + Math.min(c.d + c.c + c.dd + c.dc, 20) / 10;
  if (!n) return [...all].sort((a, b) => weight(b) - weight(a)).slice(0, limit);
  const scored: [number, IndexCo][] = [];
  for (const c of all) {
    const t = c.t.toLowerCase(), name = norm(c.n), legal = norm(c.l); let s = 0, via = "";
    if (t === n) s = 100; else if (t.startsWith(n) && n.length >= 2) s = 80;
    else if (name === n) s = 95; else if (name.startsWith(n)) s = 75; else if (name.split(" ").some((w) => w.startsWith(n))) s = 60;
    else if (legal.startsWith(n)) s = 58; else if (name.includes(n) || legal.includes(n)) s = 40;
    if (c.a && c.a.length) for (const a of c.a) { if (a === n) { s = Math.max(s, 92); via = a; } else if (a.startsWith(n) && n.length >= 3) { s = Math.max(s, 70); via = a; } }
    if (s) scored.push([s + weight(c) + (n.length / Math.max(name.length, 1)) * 10, c]);
  }
  return scored.sort((a, b) => b[0] - a[0]).slice(0, limit).map((x) => x[1]);
}
export function matchedAlias(c: IndexCo, q: string): string | null {
  const n = norm(q); if (!n || norm(c.n).includes(n) || c.t.toLowerCase() === n) return null;
  return (c.a ?? []).find((a) => a === n || a.startsWith(n)) ?? null;
}
