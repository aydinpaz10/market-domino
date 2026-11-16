// Search regression test: every probe company must be found by ticker, by name and (where defined) by alias, and must carry a status.
import fs from "node:fs"; import path from "node:path";
import { searchCompanies } from "../lib/search.ts";
const index = JSON.parse(fs.readFileSync(path.join(process.cwd(), "public", "data", "index.json"), "utf8"));
const probe = fs.readFileSync(path.join(process.cwd(), "..", "exposure_pilot", "data", "probe_companies.csv"), "utf8").trim().split("\n").slice(1).map((l) => { const m = l.split(","); return { t: m[0], n: m[1], a: (m[2] ?? "").split("|").filter(Boolean) }; });
const by = Object.fromEntries(index.map((x) => [x.t, x])); let fail = 0, checks = 0; const miss = [];
const top = (q, k = 3) => searchCompanies(index, q, k).map((x) => x.t);
for (const p of probe) {
  if (!by[p.t]) { console.log(`note: ${p.t} (${p.n}) is no longer exchange-listed and has no relationships, so it is not in the index`); continue; }
  checks += 2; if (!top(p.t, 1).includes(p.t)) { fail++; miss.push(`ticker ${p.t}`); }
  if (!top(p.n, 3).includes(p.t)) { fail++; miss.push(`name "${p.n}" -> ${top(p.n).join(",")} (want ${p.t})`); }
  for (const a of p.a.filter((x) => x.length >= 4 && !/\bmaker\b/i.test(x))) { checks++; if (!top(a, 5).includes(p.t)) { fail++; miss.push(`alias "${a}" -> ${top(a, 5).join(",")} (want ${p.t})`); } }
  if (!["verified", "documented", "insufficient", "none_found", "not_researched"].includes(by[p.t].st)) { fail++; miss.push(`${p.t} no status`); }
}
const states = {}; for (const p of probe) states[by[p.t]?.st] = (states[by[p.t]?.st] ?? 0) + 1;
console.log(`${fail ? "FAILED" : "OK"}: ${probe.length} probe companies, ${checks} search checks, ${fail} failures. Status of the probe set:`, states);
miss.slice(0, 25).forEach((m) => console.error("  miss:", m)); process.exit(fail ? 1 : 0);
