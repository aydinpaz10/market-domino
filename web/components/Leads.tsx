"use client";
import { dataUrl } from "@/lib/paths";
import { Fragment, useEffect, useMemo, useState } from "react";
import type { Lead } from "@/lib/types";
import { csv, download, pct as fmtPct } from "@/lib/format";
import { EvidenceQuote, SecButton } from "./ui";

export function Leads() {
  const [all, setAll] = useState<Lead[] | null>(null); const [err, setErr] = useState(false);
  const [methods, setMethods] = useState<string[]>([]); const [min, setMin] = useState(10); const [q, setQ] = useState(""); const [open, setOpen] = useState<number | null>(null);
  useEffect(() => { fetch(dataUrl("candidates.json")).then((r) => r.json()).then(setAll).catch(() => setErr(true)); }, []);
  const kinds = useMemo(() => [...new Set((all ?? []).map((l) => l.method))], [all]);
  const rows = useMemo(() => (all ?? []).filter((l) => (!methods.length || methods.includes(l.method)) && l.pct >= min && (!q || (l.supplierName + l.supplier + l.customer).toLowerCase().includes(q.toLowerCase()))), [all, methods, min, q]);
  return (
    <div className="container-x">
      <div role="note" className="flex gap-4 rounded-2xl border border-warn/35 bg-warn/[0.06] p-5">
        <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#f6b94c" strokeWidth="2" className="mt-0.5 shrink-0" aria-hidden="true"><path d="M12 9v4m0 4h.01M10.3 3.9 1.8 18a2 2 0 0 0 1.7 3h17a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0Z" strokeLinecap="round" strokeLinejoin="round" /></svg>
        <div className="text-sm leading-relaxed text-warn/95"><b className="text-warn">These are leads, not verified data.</b> In our review samples roughly 70–80% of rows in these groups were correct, against 100% on the verified set (a small sample). Typical mistakes: the wrong year, an aggregate of several customers, a company’s own joint venture. Use them to find filings to read. Nothing here feeds the explorer, screener or simulator.</div>
      </div>
      <div className="card mt-5 p-5">
        <div className="grid gap-4 md:grid-cols-[1fr_1fr_240px] md:items-end">
          <div><div className="mb-2 text-sm text-muted">How it was found</div><div className="flex flex-wrap gap-2">{kinds.map((k) => (<button key={k} aria-pressed={methods.includes(k)} onClick={() => setMethods((s) => (s.includes(k) ? s.filter((x) => x !== k) : [...s, k]))} className={`chip ${methods.includes(k) ? "chip-warn" : "hover:text-fg"}`}>{k}</button>))}</div></div>
          <label className="block text-sm"><div className="mb-2 flex justify-between text-muted"><span>At least</span><span className="num text-fg">{min}% of revenue</span></div><input type="range" min={5} max={90} step={5} value={min} onChange={(e) => setMin(+e.target.value)} className="w-full accent-[#f6b94c]" /></label>
          <input className="field" placeholder="Search supplier or customer" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search leads" />
        </div>
      </div>
      <div className="mt-4 flex items-center justify-between text-sm text-muted"><span><b className="num text-fg">{rows.length}</b> lead rows</span><button className="btn" onClick={() => download("market-domino-leads.csv", csv(rows.map((r) => ({ supplier: r.supplier, company: r.supplierName, customer_as_extracted: r.customer, fiscal_year: r.fy, pct_of_revenue: r.pct, method: r.method, measured_accuracy: r.measuredPrecision, filing: r.filingUrl }))))}>Export CSV</button></div>
      <div className="card mt-3 overflow-hidden"><div className="max-h-[70vh] overflow-auto scrollbar-thin"><table className="table-x min-w-[820px]">
        <thead><tr><th>Supplier</th><th>Customer (as extracted)</th><th>FY</th><th>Share</th><th>How found</th><th>Group accuracy</th><th></th></tr></thead>
        <tbody>
          {!all && !err && <tr><td colSpan={7} className="p-10 text-center text-muted">Loading…</td></tr>}
          {err && <tr><td colSpan={7} className="p-10 text-center text-bad">Could not load leads.</td></tr>}
          {rows.map((r, i) => (<Fragment key={`${r.supplier}-${r.customer}-${r.fy}-${i}`}>
            <tr className="cursor-pointer" onClick={() => setOpen(open === i ? null : i)}>
              <td><span className="num mr-2 text-xs text-warn">{r.supplier}</span><span className="font-medium">{r.supplierName}</span></td><td>{r.customer}</td><td className="num text-muted">{r.fy}</td><td className="num font-semibold">{fmtPct(r.pct)}</td>
              <td className="text-xs text-muted">{r.method}</td><td className="text-xs text-warn">{r.measuredPrecision}</td><td className="text-right text-dim">{open === i ? "−" : "+"}</td></tr>
            {open === i && <tr><td colSpan={7} className="bg-surface/60"><div className="grid gap-4 py-2 md:grid-cols-[1fr_auto] md:items-start"><EvidenceQuote evidence={r.evidence} pct={r.pct} names={[r.customer, r.supplierName.split(" ")[0]]} confirmed={false} /><div className="space-y-3"><SecButton href={r.filingUrl} /><p className="max-w-[220px] text-xs text-dim">Check the figure and the year in the filing before using it.</p></div></div></td></tr>}
          </Fragment>))}
        </tbody></table></div></div>
      <p className="mt-3 text-xs text-dim">Not shown at all: names read from text that could not be matched to a listed company (about 45% correct in review) and ambiguous multi-year sentences.</p>
    </div>
  );
}
