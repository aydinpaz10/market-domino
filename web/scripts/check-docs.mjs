// Documentation consistency test: every statistic quoted in docs/stats.json, docs/STATS.md and the README block must equal what the exported data says.
import fs from "node:fs"; import path from "node:path";
const root = path.join(process.cwd(), ".."); const D = path.join(process.cwd(), "public", "data"); const rd = (f) => JSON.parse(fs.readFileSync(path.join(D, f), "utf8"));
const meta = rd("meta.json"), pairs = rd("pairs.json"), docs = rd("documented.json"), index = rd("index.json"), leads = rd("candidates.json");
const stats = JSON.parse(fs.readFileSync(path.join(root, "docs", "stats.json"), "utf8")); const readme = fs.readFileSync(path.join(root, "README.md"), "utf8"); const statsMd = fs.readFileSync(path.join(root, "docs", "STATS.md"), "utf8");
let fail = 0; const ok = (c, m) => { if (!c) { fail++; console.error("FAIL:", m); } };
const vs = new Set(pairs.map((p) => p.supplier)), vc = new Set(pairs.map((p) => p.customer)), vco = new Set([...vs, ...vc]), dco = new Set(docs.flatMap((d) => [d.supplier, d.customer]));
const actual = { verified_relationships: pairs.length, verified_suppliers: vs.size, verified_customers: vc.size, companies_with_verified: vco.size, companies_in_both_roles: [...vs].filter((x) => vc.has(x)).length,
  verified_text_confirmed: pairs.filter((p) => p.confirmed).length, verified_xbrl_only: pairs.filter((p) => !p.confirmed).length, documented_links: docs.length, companies_with_documented: dco.size,
  documented_only_companies: [...dco].filter((x) => !vco.has(x)).length, searchable_companies: index.length, unverified_lead_rows: leads.length, listed_companies_universe: meta.listedUniverse, listed_companies_screened: meta.screened, annual_reports_read: meta.annualReportsRead };
for (const [k, v] of Object.entries(actual)) ok(stats[k] === v, `docs/stats.json ${k}=${stats[k]} but the data says ${v} (run exposure_pilot/scripts/34_sync_stats.py)`);
const block = (readme.match(/<!-- STATS:START -->([\s\S]*?)<!-- STATS:END -->/) ?? [])[1]; ok(!!block && block.trim().length > 50, "README stats block missing or empty");
const f = (n) => n.toLocaleString("en-US");
for (const [label, val] of [["Verified relationships", f(actual.verified_relationships)], ["Companies with verified relationships", f(actual.companies_with_verified)], ["Documented links (no percentage)", f(actual.documented_links)], ["Searchable companies", f(actual.searchable_companies)], ["Listed companies screened", `${f(actual.listed_companies_screened)} of ${f(actual.listed_companies_universe)}`]]) {
  ok(block && new RegExp(`\\|\\s*${label.replace(/[()]/g, "\\$&")}\\s*\\|\\s*${val.replace(/,/g, ",")}\\s*\\|`).test(block), `README block: "${label}" should be ${val}`); ok(statsMd.includes(val), `docs/STATS.md does not contain ${val}`);
}
ok(actual.searchable_companies === new Set([...vco, ...dco]).size, "searchable must equal companies with verified or documented evidence");
ok(!/\b141 suppliers\b|\b222 relationships\b|\b105 customers\b/.test(readme), "README still quotes retired first-release figures (141 suppliers / 222 relationships / 105 customers)");
console.log(`${fail ? "FAILED" : "OK"}: documentation statistics match the exported data (${Object.keys(actual).length} figures checked)`); process.exit(fail ? 1 : 0);
