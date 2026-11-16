"use client";
import Link from "next/link";
import { useMemo, useState } from "react";
import type { Pair } from "@/lib/types";
import { colorFor } from "@/lib/industry";
import { csv, download, pct as fmtPct } from "@/lib/format";
import { ConfidenceChip, Sparkline } from "./ui";

type SRow = { t: string; name: string; industry: string; top: Pair; n: number; sum: number; years: number; confirmed: boolean };
type CRow = { t: string; name: string; n: number; med: number; max: Pair; big: number };
const median = (v: number[]) => { const s = [...v].sort((a, b) => a - b); const m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };

export function Screener({ pairs, industries }: { pairs: Pair[]; industries: string[] }) {
  const [view, setView] = useState<"suppliers" | "customers">("suppliers");
  const [minPct, setMinPct] = useState(25); const [minYears, setMinYears] = useState(1); const [conf, setConf] = useState(false); const [inds, setInds] = useState<string[]>([]); const [q, setQ] = useState("");
  const [sortKey, setSortKey] = useState("top"); const [desc, setDesc] = useState(true);
  const f = useMemo(() => pairs.filter((p) => p.years >= minYears && (!conf || p.confirmed) && (!inds.length || inds.includes(p.industry))), [pairs, minYears, conf, inds]);
  const sup: SRow[] = useMemo(() => {
    const m = new Map<string, Pair[]>(); f.forEach((p) => m.set(p.supplier, [...(m.get(p.supplier) ?? []), p]));
    return [...m.values()].map((g) => { const top = [...g].sort((a, b) => b.latestPct - a.latestPct)[0]; return { t: top.supplier, name: top.supplierName, industry: top.industry, top, n: g.length, sum: g.reduce((a, b) => a + b.latestPct, 0), years: Math.max(...g.map((x) => x.years)), confirmed: g.every((x) => x.confirmed) }; })
      .filter((r) => r.top.latestPct >= minPct && (!q || (r.name + r.t + r.top.customerName).toLowerCase().includes(q.toLowerCase())));
  }, [f, minPct, q]);
  const cus: CRow[] = useMemo(() => {
    const m = new Map<string, Pair[]>(); f.forEach((p) => m.set(p.customer, [...(m.get(p.customer) ?? []), p]));
    return [...m.values()].map((g) => { const max = [...g].sort((a, b) => b.latestPct - a.latestPct)[0]; return { t: max.customer, name: max.customerName, n: g.length, med: median(g.map((x) => x.latestPct)), max, big: g.filter((x) => x.latestPct >= 25).length }; })
      .filter((r) => (!q || (r.name + r.t).toLowerCase().includes(q.toLowerCase())) && r.max.latestPct >= minPct);
  }, [f, minPct, q]);
  const sortBy = <T,>(rows: T[], get: (r: T) => number | string) => [...rows].sort((a, b) => { const x = get(a), y = get(b); const c = typeof x === "number" && typeof y === "number" ? x - y : String(x).localeCompare(String(y)); return desc ? -c : c; });
  const Th = ({ k, children }: { k: string; children: React.ReactNode }) => (<th><button onClick={() => { if (sortKey === k) setDesc(!desc); else { setSortKey(k); setDesc(true); } }} className="inline-flex items-center gap-1 uppercase tracking-[0.04em] hover:text-fg">{children}{sortKey === k && <span aria-hidden="true">{desc ? "↓" : "↑"}</span>}</button></th>);
  const sRows = sortBy(sup, (r) => ({ top: r.top.latestPct, name: r.name, n: r.n, sum: r.sum, years: r.years } as Record<string, number | string>)[sortKey] ?? r.top.latestPct);
  const cRows = sortBy(cus, (r) => ({ n: r.n, med: r.med, max: r.max.latestPct, big: r.big, name: r.name } as Record<string, number | string>)[sortKey] ?? r.n);
  const toggleInd = (i: string) => setInds((s) => (s.includes(i) ? s.filter((x) => x !== i) : [...s, i]));
  const exportCsv = () => download(`market-domino-${view}.csv`, csv(view === "suppliers"
    ? sRows.map((r) => ({ ticker: r.t, company: r.name, industry: r.industry, top_customer: r.top.customerName, top_pct_of_revenue: r.top.latestPct, fiscal_year: r.top.latestFy, disclosed_customers: r.n, sum_disclosed_pct: r.sum.toFixed(1), filing: r.top.filingUrl }))
    : cRows.map((r) => ({ ticker: r.t, company: r.name, dependent_suppliers: r.n, median_pct: r.med.toFixed(1), highest_pct: r.max.latestPct, most_dependent_supplier: r.max.supplierName }))));

  return (
    <div className="container-x">
      <div className="card p-5">
        <div className="flex flex-wrap items-center gap-3">
          <div className="inline-flex rounded-xl border border-line2 bg-surface p-1" role="tablist" aria-label="View">
            {([["suppliers", "Suppliers by concentration"], ["customers", "Most depended-on customers"]] as const).map(([k, l]) => (<button key={k} role="tab" aria-selected={view === k} onClick={() => { setView(k); setSortKey(k === "suppliers" ? "top" : "n"); setDesc(true); }} className={`rounded-lg px-4 py-2 text-sm font-medium transition ${view === k ? "bg-brand/15 text-brand" : "text-muted hover:text-fg"}`}>{l}</button>))}
          </div>
          <input className="field !w-64 sm:ml-auto" placeholder="Filter by company or ticker" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Filter results" />
          <button className="btn" onClick={exportCsv}>Export CSV</button>
        </div>
        <div className="mt-5 grid gap-5 md:grid-cols-3">
          <label className="block text-sm"><div className="mb-2 flex justify-between text-muted"><span>{view === "suppliers" ? "Top customer at least" : "Highest dependent at least"}</span><span className="num text-fg">{minPct}% of revenue</span></div><input type="range" min={0} max={90} step={5} value={minPct} onChange={(e) => setMinPct(+e.target.value)} className="w-full accent-[#7aa2ff]" /></label>
          <label className="block text-sm"><div className="mb-2 flex justify-between text-muted"><span>Years disclosed at least</span><span className="num text-fg">{minYears}</span></div><input type="range" min={1} max={4} value={minYears} onChange={(e) => setMinYears(+e.target.value)} className="w-full accent-[#7aa2ff]" /></label>
          <label className="flex items-end gap-2 pb-1 text-sm text-muted"><input type="checkbox" checked={conf} onChange={(e) => setConf(e.target.checked)} className="h-4 w-4 accent-[#7aa2ff]" />Text-confirmed evidence only</label>
        </div>
        <div className="mt-4 flex flex-wrap gap-2">{industries.map((i) => (<button key={i} onClick={() => toggleInd(i)} aria-pressed={inds.includes(i)} className={`chip transition ${inds.includes(i) ? "chip-brand" : "hover:text-fg"}`}><span className="h-2 w-2 rounded-full" style={{ background: colorFor(i) }} />{i}</button>))}</div>
      </div>

      <div className="mt-4 text-sm text-muted"><b className="num text-fg">{view === "suppliers" ? sRows.length : cRows.length}</b> {view === "suppliers" ? "suppliers" : "customers"} match</div>
      <div className="card mt-3 overflow-hidden"><div className="max-h-[70vh] overflow-auto scrollbar-thin">
        {view === "suppliers" ? (
          <table className="table-x min-w-[860px]"><thead><tr><Th k="name">Supplier</Th><th>Industry</th><th>Top customer</th><Th k="top">Share</Th><Th k="n">Customers</Th><Th k="sum">Sum disclosed</Th><th>Trend</th><Th k="years">Years</Th><th>Evidence</th></tr></thead>
            <tbody>{sRows.map((r) => (<tr key={r.t}>
              <td><Link href={`/company/${r.t}/`} className="group flex items-center gap-2.5"><span className="num w-14 shrink-0 text-xs text-brand">{r.t}</span><span className="font-medium group-hover:text-brand">{r.name}</span></Link></td>
              <td className="text-muted"><span className="inline-flex items-center gap-2"><span className="h-2 w-2 rounded-full" style={{ background: colorFor(r.industry) }} />{r.industry}</span></td>
              <td><Link href={`/company/${r.top.customer}/`} className="hover:text-brand">{r.top.customerName}</Link></td>
              <td className="num font-semibold">{fmtPct(r.top.latestPct)}</td><td className="num text-muted">{r.n}</td><td className="num text-muted" title="Lower bound: only disclosed, matched customers">{fmtPct(r.sum)}</td>
              <td><Sparkline values={r.top.trend.map((x) => x[1])} color={colorFor(r.industry)} /></td><td className="num text-muted">{r.years}</td><td><ConfidenceChip confirmed={r.confirmed} compact source={r.top.source} /></td></tr>))}</tbody></table>
        ) : (
          <table className="table-x min-w-[720px]"><thead><tr><Th k="name">Customer</Th><Th k="n">Dependent suppliers</Th><Th k="med">Median share</Th><Th k="max">Highest</Th><Th k="big">At or above 25%</Th><th>Most dependent supplier</th></tr></thead>
            <tbody>{cRows.map((r) => (<tr key={r.t}><td><Link href={`/company/${r.t}/`} className="group flex items-center gap-2.5"><span className="num w-14 shrink-0 text-xs text-brand">{r.t}</span><span className="font-medium group-hover:text-brand">{r.name}</span></Link></td>
              <td className="num font-semibold">{r.n}</td><td className="num text-muted">{fmtPct(r.med)}</td><td className="num">{fmtPct(r.max.latestPct)}</td><td className="num text-muted">{r.big}</td><td><Link href={`/company/${r.max.supplier}/`} className="hover:text-brand">{r.max.supplierName}</Link></td></tr>))}</tbody></table>
        )}
        {(view === "suppliers" ? sRows.length : cRows.length) === 0 && <div className="p-10 text-center text-sm text-muted">No results with these filters. Try lowering the threshold.</div>}
      </div></div>
      <p className="mt-3 text-xs text-dim">“Sum disclosed” adds only customers that were disclosed and matched to a listed company, so it is a lower bound on concentration. Percentages are of each supplier’s own revenue in its latest disclosed fiscal year.</p>
    </div>
  );
}
