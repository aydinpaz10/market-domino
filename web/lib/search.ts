import type { CompanyIdx } from "./types";

const norm = (s: string) => s.toLowerCase().replace(/[^a-z0-9 ]+/g, " ").replace(/\s+/g, " ").trim();

export function searchCompanies(all: CompanyIdx[], q: string, limit = 8): CompanyIdx[] {
  const n = norm(q);
  if (!n) return [...all].sort((a, b) => b.d + b.c - (a.d + a.c)).slice(0, limit);
  const scored: [number, CompanyIdx][] = [];
  for (const c of all) {
    const t = c.t.toLowerCase(), name = norm(c.n), legal = norm(c.l);
    let s = 0;
    if (t === n) s = 100; else if (t.startsWith(n)) s = 80;
    else if (name.startsWith(n)) s = 75; else if (name.split(" ").some((w) => w.startsWith(n))) s = 60;
    else if (name.includes(n) || legal.includes(n)) s = 40;
    if (s) scored.push([s + Math.min(c.d + c.c, 20) / 10 + (n.length / Math.max(name.length, 1)) * 12, c]);
  }
  return scored.sort((a, b) => b[0] - a[0]).slice(0, limit).map((x) => x[1]);
}
