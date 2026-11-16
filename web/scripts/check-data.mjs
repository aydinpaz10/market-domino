// Data integrity checks for the exported JSON (run: npm run test:data). Exits non-zero on any failure.
import fs from "node:fs"; import path from "node:path";
const D = path.join(process.cwd(), "public", "data"); const rd = (f) => JSON.parse(fs.readFileSync(path.join(D, f), "utf8"));
const meta = rd("meta.json"), companies = rd("companies.json"), pairs = rd("pairs.json"), leads = rd("candidates.json"), research = rd("research.json");
let fail = 0; const ok = (c, m) => { if (!c) { fail++; console.error("FAIL:", m); } };
const SEC = /^https:\/\/www\.sec\.gov\/Archives\/edgar\/data\/\d+\/\d{18}\/?(?:[\w.\-]+)?$/;
const has = (ev, p) => [p.toFixed(1), p.toFixed(1).replace(/\.0$/, ""), String(Math.round(p))].some((f) => new RegExp(`(?<![\\d.])${f.replace(".", "\\.")}(?:\\.0+)?\\s?(?:%|percent)`).test(ev));

ok(pairs.length === meta.relationships, `pairs ${pairs.length} != meta ${meta.relationships}`);
ok(new Set(pairs.map((p) => p.supplier + ">" + p.customer)).size === pairs.length, "duplicate pairs");
ok(companies.length === meta.companies, "company count");
ok(new Set(pairs.map((p) => p.supplier)).size === meta.suppliers && new Set(pairs.map((p) => p.customer)).size === meta.customers, "supplier/customer counts");
let confirmedPts = 0, pts = 0;
for (const p of pairs) {
  ok(SEC.test(p.filingUrl), `bad SEC url ${p.supplier}>${p.customer}: ${p.filingUrl}`);
  ok(p.latestPct >= 5 && p.latestPct <= 100, `pct out of range ${p.supplier}>${p.customer}`);
  ok(p.supplier !== p.customer, "self relationship");
}
for (const c of companies) {
  const f = rd(`company/${c.t}.json`);
  ok(f.ticker === c.t, `company file ticker ${c.t}`); ok(f.dependents.length === c.d && f.customers.length === c.c, `edge counts ${c.t}`);
  for (const e of [...f.dependents, ...f.customers]) {
    ok(SEC.test(e.filingUrl), `bad url in ${c.t}`); ok(e.series.length >= 1 && e.series.at(-1).pct === e.latestPct, `series/latest mismatch ${c.t}>${e.ticker}`);
    ok(e.series.every((s, i, a) => i === 0 || a[i - 1].fy < s.fy), `series not ascending ${c.t}>${e.ticker}`);
    for (const s of e.series) { pts++; if (s.confirmed) { confirmedPts++; ok(has(s.evidence, s.pct), `confirmed point lacks its percent in evidence: ${c.t}>${e.ticker} FY${s.fy}`); } }
  }
}
const vset = new Set(pairs.map((p) => p.supplier + ">" + p.customerTicker));
ok(leads.length === meta.candidateRows, "lead count");
for (const l of leads) { ok(SEC.test(l.filingUrl), "bad lead url"); ok(!l.customerTicker || !pairs.some((p) => p.supplier === l.supplier && p.customer === l.customerTicker), `lead duplicates verified pair ${l.supplier}>${l.customerTicker}`); ok(/about \d+%/.test(l.measuredPrecision), "lead lacks accuracy label"); }
ok(research.links.length === meta.eventStudyLinks && research.links.every((l) => SEC.test(l.url) && l.quote.length > 20), "research links lack url/quote");
ok(!Object.keys(research).includes("events"), "per-event price-derived data must not be exported");
// Static output exists for every company page
if (fs.existsSync(path.join(process.cwd(), "out"))) for (const c of companies) ok(fs.existsSync(path.join(process.cwd(), "out", "company", c.t, "index.html")), `missing static page ${c.t}`);
console.log(`${fail ? "FAILED" : "OK"}: ${pairs.length} pairs, ${companies.length} company pages, ${pts} yearly points (${confirmedPts} text-confirmed, each verified to contain its percent), ${leads.length} leads, ${research.links.length} research links`);
process.exit(fail ? 1 : 0);
