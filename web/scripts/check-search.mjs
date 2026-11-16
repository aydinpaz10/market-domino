// Search regression test: evidence-only index, exact ticker/name priority, aliases, and absence of companies without evidence.
import fs from "node:fs"; import path from "node:path";
import { searchCompanies } from "../lib/search.ts";
const D = path.join(process.cwd(), "public", "data"); const rd = (f) => JSON.parse(fs.readFileSync(path.join(D, f), "utf8"));
const index = rd("index.json"), pairs = rd("pairs.json"), docs = rd("documented.json");
const probe = fs.readFileSync(path.join(process.cwd(), "..", "exposure_pilot", "data", "probe_companies.csv"), "utf8").trim().split("\n").slice(1).map((l) => { const m = l.split(","); return { t: m[0], n: m[1], a: (m[2] ?? "").split("|").filter(Boolean) }; });
const evidence = new Set(); for (const p of pairs) { evidence.add(p.supplier); evidence.add(p.customer); } for (const d of docs) { evidence.add(d.supplier); evidence.add(d.customer); }
const by = Object.fromEntries(index.map((x) => [x.t, x])); let fail = 0, checks = 0; const miss = [];
const f = (m) => { fail++; miss.push(m); }; const top = (q, k = 3) => searchCompanies(index, q, k).map((x) => x.t);
let inIdx = 0, absent = 0;
for (const p of probe) {
  if (evidence.has(p.t)) {                                  // has evidence -> must be findable by ticker, name and alias
    inIdx++; checks += 2; if (!by[p.t]) { f(`${p.t} has evidence but is not in the index`); continue; }
    if (!top(p.t, 1).includes(p.t)) f(`ticker ${p.t} -> ${top(p.t, 3)}`); if (!top(p.n, 3).includes(p.t)) f(`name "${p.n}" -> ${top(p.n)} (want ${p.t})`);
    for (const a of p.a.filter((x) => x.length >= 4 && !/\bmaker\b/i.test(x))) { checks++; if (!top(a, 5).includes(p.t)) f(`alias "${a}" -> ${top(a, 5)} (want ${p.t})`); }
  } else {                                                    // no evidence -> must NOT be searchable by ticker or name
    absent++; checks += 2; if (by[p.t]) f(`${p.t} has no evidence but is in the index`);
    if (top(p.t, 8).includes(p.t) || top(p.n, 8).includes(p.t)) f(`${p.t} (no evidence) appeared in search results`);
  }
}
// ranking: exact ticker / exact name beat everything else
const RANK = [["WMT", "WMT"], ["walmart", "WMT"], ["Walmart", "WMT"], ["amazon", "AMZN"], ["AMZN", "AMZN"], ["apple", "AAPL"], ["AAPL", "AAPL"], ["target", "TGT"], ["TGT", "TGT"], ["ford", "F"], ["F", "F"], ["T", "T"], ["at&t", "T"], ["home depot", "HD"], ["hd", "HD"], ["costco", "COST"], ["mckesson", "MCK"], ["google", "GOOGL"]];
for (const [q, want] of RANK) { checks++; if (by[want] && top(q, 1)[0] !== want) f(`ranking "${q}" -> ${top(q, 3)} (want ${want} first)`); }
checks++; if (!(by.WMT && by.WMT.d > 0)) f("Walmart must be searchable via suppliers that disclose it");
checks++; if (searchCompanies(index, "zzzzqqqq", 5).length) f("nonsense query returned results");
console.log(`${fail ? "FAILED" : "OK"}: ${probe.length} probe companies (${inIdx} with evidence found by ticker/name/alias, ${absent} without evidence correctly absent), ${checks} checks, ${fail} failures`);
miss.slice(0, 25).forEach((m) => console.error("  miss:", m)); process.exit(fail ? 1 : 0);
