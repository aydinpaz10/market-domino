"use client";
import { dataUrl } from "@/lib/paths";
import Link from "next/link";
import { Fragment, useEffect, useMemo, useState } from "react";
import type { Doc } from "@/lib/types";
import { csv, download } from "@/lib/format";
import { EvidenceQuote, SecButton } from "./ui";

const CUE: Record<string, string> = { customer_list: "Listed among customers", named_largest_customer: "Named as largest customer" };
export function Documented() {
  const [all, setAll] = useState<Doc[] | null>(null); const [q, setQ] = useState(""); const [open, setOpen] = useState<number | null>(null);
  useEffect(() => { fetch(dataUrl("documented.json")).then((r) => r.json()).then(setAll).catch(() => setAll([])); }, []);
  const rows = useMemo(() => (all ?? []).filter((d) => !q || (d.supplierName + d.supplier + d.customerName + d.customer).toLowerCase().includes(q.toLowerCase())), [all, q]);
  return (
    <div className="container-x">
      <div role="note" className="rounded-2xl border border-dashed border-brand/40 bg-brand/[0.05] p-5 text-sm leading-relaxed text-muted"><b className="text-brand">Documented, not measured.</b> Each row is a filing that names a company as a customer without a revenue percentage we could verify. We show the sentence and the filing so you can judge it. These rows are <b className="text-fg">never</b> used by the explorer’s numbers, the screener or the shock simulator, and no revenue at risk is calculated from them.</div>
      <div className="mt-5 flex flex-wrap items-center gap-3"><input className="field !w-72" placeholder="Search a company" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search documented links" />
        <span className="text-sm text-muted"><b className="num text-fg">{rows.length}</b> documented links</span>
        <button className="btn ml-auto" onClick={() => download("market-domino-documented.csv", csv(rows.map((r) => ({ supplier: r.supplier, company: r.supplierName, named_customer: r.customerName, customer_ticker: r.customer, fiscal_year: r.fy, how_named: r.cue, filing: r.filingUrl }))))}>Export CSV</button></div>
      <div className="card mt-4 overflow-hidden"><div className="max-h-[70vh] overflow-auto scrollbar-thin"><table className="table-x min-w-[760px]"><thead><tr><th>Supplier</th><th>Names as a customer</th><th>How</th><th>FY</th><th></th></tr></thead><tbody>
        {!all && <tr><td colSpan={5} className="p-10 text-center text-muted">Loading…</td></tr>}
        {all && !rows.length && <tr><td colSpan={5} className="p-10 text-center text-muted">No documented links match.</td></tr>}
        {rows.map((r, i) => (<Fragment key={`${r.supplier}-${r.customer}`}>
          <tr className="cursor-pointer" onClick={() => setOpen(open === i ? null : i)}>
            <td><Link href={`/company/${r.supplier}/`} className="group flex items-center gap-2.5" onClick={(e) => e.stopPropagation()}><span className="num w-14 shrink-0 text-xs text-brand">{r.supplier}</span><span className="font-medium group-hover:text-brand">{r.supplierName}</span></Link></td>
            <td><Link href={`/company/${r.customer}/`} className="hover:text-brand" onClick={(e) => e.stopPropagation()}>{r.customerName}</Link> <span className="num text-xs text-dim">{r.customer}</span></td>
            <td className="text-xs text-muted">{CUE[r.cue] ?? "Documented"}</td><td className="num text-muted">{r.fy}</td><td className="text-right text-dim">{open === i ? "−" : "+"}</td></tr>
          {open === i && <tr><td colSpan={5} className="bg-surface/60"><div className="grid gap-4 py-2 md:grid-cols-[1fr_auto] md:items-start"><div><EvidenceQuote evidence={r.evidence} pct={-1} names={[r.nameInFiling, r.customerName]} confirmed={false} /><p className="mt-2 text-xs text-dim">Named in the filing as “{r.nameInFiling}”.</p></div><SecButton href={r.filingUrl} /></div></td></tr>}
        </Fragment>))}</tbody></table></div></div>
    </div>
  );
}
