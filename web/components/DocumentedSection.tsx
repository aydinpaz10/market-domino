"use client";
import Link from "next/link";
import { useState } from "react";
import type { DocEdge } from "@/lib/types";
import { EvidenceQuote, SecButton } from "./ui";

const CUE: Record<string, string> = { customer_list: "Listed among customers", named_largest_customer: "Named as largest customer" };

function Item({ e, side }: { e: DocEdge; side: string }) {
  const [open, setOpen] = useState(false);
  return (
    <li className="border-b border-line/60 last:border-0">
      <button className="flex w-full items-center gap-3 px-5 py-3 text-left hover:bg-white/[0.03]" onClick={() => setOpen(!open)} aria-expanded={open}>
        <span className="num w-14 shrink-0 text-xs text-brand">{e.ticker}</span><span className="flex-1 text-sm font-medium">{e.name}</span>
        <span className="chip hidden sm:inline-flex">{CUE[e.cue] ?? "Documented"}</span><span className="num text-xs text-dim">FY{e.fy}</span><span className="text-dim">{open ? "−" : "+"}</span>
      </button>
      {open && (<div className="grid gap-3 px-5 pb-5 md:grid-cols-[1fr_auto] md:items-start"><div><EvidenceQuote evidence={e.evidence} pct={-1} names={[e.nameInFiling, e.name]} confirmed={false} />
        <p className="mt-2 text-xs text-dim">{side} Named in the filing as “{e.nameInFiling}”.</p></div>
        <div className="space-y-2"><SecButton href={e.filingUrl} /><Link href={`/company/${e.ticker}/`} className="btn w-full justify-center">Explore {e.ticker} →</Link></div></div>)}
    </li>
  );
}

export function DocumentedSection({ name, asCustomer, asSupplier }: { name: string; asCustomer: DocEdge[]; asSupplier: DocEdge[] }) {
  if (!asCustomer.length && !asSupplier.length) return null;
  return (
    <section className="mt-10" aria-label="Documented relationships without a revenue percentage">
      <div className="rounded-2xl border border-dashed border-brand/35 bg-brand/[0.04] p-5">
        <div className="flex flex-wrap items-center gap-3"><span className="chip chip-brand">Documented · no percentage</span><h2 className="text-lg font-semibold tracking-tight">Also named in filings</h2></div>
        <p className="mt-2 max-w-3xl text-sm leading-relaxed text-muted">These companies are named as customers in a filing, but the filing gives no revenue percentage we could verify. They are kept apart from the numbers above, are not used by the screener or the shock simulator, and no revenue at risk is calculated from them.</p>
        <div className="mt-5 grid gap-5 lg:grid-cols-2">
          {asCustomer.length > 0 && (<div className="card overflow-hidden"><div className="border-b border-line px-5 py-3 text-sm font-medium">Companies that name {name} as a customer <span className="num text-dim">({asCustomer.length})</span></div><ul>{asCustomer.map((e) => <Item key={e.ticker} e={e} side={`${e.name}’s filing lists ${name} among its customers.`} />)}</ul></div>)}
          {asSupplier.length > 0 && (<div className="card overflow-hidden"><div className="border-b border-line px-5 py-3 text-sm font-medium">Customers {name} names <span className="num text-dim">({asSupplier.length})</span></div><ul>{asSupplier.map((e) => <Item key={e.ticker} e={e} side={`${name}’s filing lists ${e.name} among its customers.`} />)}</ul></div>)}
        </div>
      </div>
    </section>
  );
}
