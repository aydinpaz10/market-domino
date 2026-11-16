// Data integrity checks for the exported JSON (run: npm run test:data). Exits non-zero on any failure.
import fs from "node:fs"; import path from "node:path";
const D = path.join(process.cwd(), "public", "data"); const rd = (f) => JSON.parse(fs.readFileSync(path.join(D, f), "utf8"));
const meta = rd("meta.json"), companies = rd("companies.json"), pairs = rd("pairs.json"), leads = rd("candidates.json"), research = rd("research.json"), docs = rd("documented.json"), index = rd("index.json");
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
const ST = new Set(["verified", "documented", "insufficient", "none_found", "not_researched"]); const RS = new Set(["verified", "documented", "insufficient", "none_found", "not_researched", "searched_none"]);
ok(index.length === meta.indexCompanies && new Set(index.map((x) => x.t)).size === index.length, "index size/uniqueness");
const verifiedT = new Set(); for (const p of pairs) { verifiedT.add(p.supplier); verifiedT.add(p.customer); }
for (const x of index) {
  ok(ST.has(x.st) && RS.has(x.ss) && RS.has(x.cs), `bad status ${x.t}`);
  ok((x.st === "verified") === (x.d + x.c > 0), `status/verified mismatch ${x.t}`);
  if (x.d + x.c > 0) ok(verifiedT.has(x.t), `${x.t} flagged verified but absent from pairs`);
  const has = fs.existsSync(path.join(D, "company", `${x.t}.json`)); ok(has === (x.st === "verified" || x.dd + x.dc > 0), `company file presence mismatch ${x.t}`);
  if (x.st === "not_researched") ok(x.p === 0 && x.d + x.c + x.dd + x.dc === 0, `not_researched company has data ${x.t}`);
}
for (const t of verifiedT) ok(index.some((x) => x.t === t), `verified ticker missing from index ${t}`);
ok(index.some((x) => x.t === "META") && index.some((x) => x.t === "TSLA") && index.some((x) => x.t === "JPM"), "major companies must be searchable (META/TSLA/JPM)");
ok(index.find((x) => x.t === "GOOGL")?.a.includes("google") && index.find((x) => x.t === "META")?.a.includes("facebook"), "aliases missing (google/facebook)");
// Static output exists for every covered company page and the status page
if (fs.existsSync(path.join(process.cwd(), "out"))) { for (const x of index.filter((y) => y.st === "verified" || y.dd + y.dc > 0)) ok(fs.existsSync(path.join(process.cwd(), "out", "company", x.t, "index.html")), `missing static page ${x.t}`); ok(fs.existsSync(path.join(process.cwd(), "out", "c", "index.html")) && fs.existsSync(path.join(process.cwd(), "out", "documented", "index.html")), "missing /c or /documented page"); }
console.log(`${fail ? "FAILED" : "OK"}: ${pairs.length} pairs, ${companies.length} company pages, ${pts} yearly points (${confirmedPts} text-confirmed, each verified to contain its percent), ${leads.length} leads, ${research.links.length} research links`);
process.exit(fail ? 1 : 0);
