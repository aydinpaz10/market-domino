// Data integrity checks for the exported JSON (run: npm run test:data). Exits non-zero on any failure.
import fs from "node:fs"; import path from "node:path";
const D = path.join(process.cwd(), "public", "data"); const rd = (f) => JSON.parse(fs.readFileSync(path.join(D, f), "utf8"));
const meta = rd("meta.json"), companies = rd("companies.json"), pairs = rd("pairs.json"), leads = rd("candidates.json"), research = rd("research.json"), docs = rd("documented.json"), index = rd("index.json");
const REQUIRED_META = ["suppliers", "customers", "relationships", "documented", "searchable", "screened", "listedUniverse", "indexCompanies", "filingsSearched", "candidateRows", "textConfirmed", "fyRange", "dataThrough", "industries"];
let fail = 0; const ok = (c, m) => { if (!c) { fail++; console.error("FAIL:", m); } };
const SEC = /^https:\/\/www\.sec\.gov\/Archives\/edgar\/data\/\d+\/\d{18}\/?(?:[\w.\-]+)?$/;
const has = (ev, p) => [p.toFixed(1), p.toFixed(1).replace(/\.0$/, ""), String(Math.round(p))].some((f) => new RegExp(`(?<![\\d.])${f.replace(".", "\\.")}(?:\\.0+)?\\s?(?:%|percent)`).test(ev));

for (const k of REQUIRED_META) ok(meta[k] !== undefined && meta[k] !== null, `meta.json is stale or incomplete: missing "${k}" (re-run exposure_pilot/scripts/28_export_web_v2.py)`);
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
  ok(f.ticker === c.t, `company file ticker ${c.t}`); ok(f.dependents.length === c.d && f.customers.length === c.c, `edge counts ${c.t}`); ok(!!f.documented && !!f.status, `company file lacks documented/status ${c.t}`);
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
// v2 additions: documented relationships and the search index
const PAIRKEY = new Set(pairs.map((p) => p.supplier + ">" + p.customer));
ok(docs.length === meta.documented, "documented count");
for (const d of docs) {
  ok(SEC.test(d.filingUrl), `bad documented url ${d.supplier}>${d.customer}`); ok(d.evidence && d.evidence.length > 25, `documented row without evidence ${d.supplier}>${d.customer}`);
  ok(!PAIRKEY.has(d.supplier + ">" + d.customer), `documented pair duplicates a verified pair ${d.supplier}>${d.customer}`);
  ok(!("pct" in d) && !("percent" in d) && !("latestPct" in d), `documented row carries a percentage ${d.supplier}>${d.customer}`);
  ok(d.supplier !== d.customer, "documented self relationship");
}
ok(pairs.every((p) => !("cue" in p)), "verified pairs must not contain documented fields");
for (const p of pairs) if (p.source === "v2") { ok(p.nameInFiling && p.resolution, `v2 pair lacks name/resolution ${p.supplier}>${p.customer}`); ok(p.confirmed === true, `v2 pair must be text-confirmed ${p.supplier}>${p.customer}`); }
// Public index = companies with at least one verified OR documented relationship (as supplier or customer). Nothing else is searchable.
ok(index.length === meta.indexCompanies && index.length === meta.searchable && new Set(index.map((x) => x.t)).size === index.length, "index size/uniqueness");
const verifiedT = new Set(); for (const p of pairs) { verifiedT.add(p.supplier); verifiedT.add(p.customer); }
const docT = new Set(); for (const d of docs) { docT.add(d.supplier); docT.add(d.customer); }
for (const x of index) {
  ok(x.d + x.c + x.dd + x.dc > 0, `searchable company without evidence: ${x.t}`);
  ok(x.st === "verified" || x.st === "documented", `bad status ${x.t}: ${x.st}`);
  ok((x.st === "verified") === (x.d + x.c > 0), `status/verified mismatch ${x.t}`);
  ok(verifiedT.has(x.t) || docT.has(x.t), `${x.t} is searchable but has no verified or documented relationship`);
  ok(fs.existsSync(path.join(D, "company", `${x.t}.json`)), `missing company file ${x.t}`);
}
for (const t of new Set([...verifiedT, ...docT])) ok(index.some((x) => x.t === t), `company with evidence missing from index ${t}`);
ok(fs.readdirSync(path.join(D, "company")).length === index.length, "company files must match the index exactly (no pages for companies without evidence)");
// Unverified leads never make a company searchable
const evidenceT = new Set([...verifiedT, ...docT]); let leadOnly = 0;
for (const l of leads) for (const t of [l.supplier, l.customerTicker]) if (t && !evidenceT.has(t)) { leadOnly++; ok(!index.some((x) => x.t === t), `lead-only company is searchable: ${t}`); }
ok(!fs.existsSync(path.join(D, "..", "..", "app", "c")), "the status-page route must not exist");
ok(meta.screened >= 1 && meta.listedUniverse >= meta.screened && meta.searchable <= meta.listedUniverse + 1000, "meta screened/searchable/universe counts");
ok(!("not_researched" in (meta.statusCounts ?? {})), "public meta must not expose non-evidence status counts");
ok(!fs.existsSync(path.join(D, "universe_status.csv")), "the internal universe file must not be published");
ok(index.every((x) => x.ss !== undefined), "role statuses missing");
// Walmart-style companies: searchable because OTHER companies disclose them, regardless of their own filing
for (const t of ["WMT", "AMZN", "HD"]) { const x = index.find((y) => y.t === t); ok(x && x.d > 0, `${t} must be searchable through suppliers that disclose it`); }
// Static output exists for every covered company page and the status page
if (fs.existsSync(path.join(process.cwd(), "out"))) { for (const x of index) ok(fs.existsSync(path.join(process.cwd(), "out", "company", x.t, "index.html")), `missing static page ${x.t}`); ok(fs.existsSync(path.join(process.cwd(), "out", "documented", "index.html")) && !fs.existsSync(path.join(process.cwd(), "out", "c", "index.html")), "missing /documented page or stray /c page"); }
console.log(`${fail ? "FAILED" : "OK"}: ${pairs.length} pairs, ${companies.length} company pages, ${pts} yearly points (${confirmedPts} text-confirmed, each verified to contain its percent), ${leads.length} leads, ${research.links.length} research links`);
process.exit(fail ? 1 : 0);
