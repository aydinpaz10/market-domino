"use client";
import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import type { Company, Edge } from "@/lib/types";
import { colorFor } from "@/lib/industry";
import { pct as fmtPct, poss, pp } from "@/lib/format";
import { DependencyGraph } from "./DependencyGraph";
import { ConfidenceChip, EvidenceQuote, SecButton, Sparkline, TrendChart } from "./ui";
import { DocumentedSection } from "./DocumentedSection";
import { StatusCards } from "./StatusCards";

type Mode = "dependents" | "customers";
const median = (v: number[]) => { const s = [...v].sort((a, b) => a - b); const m = s.length >> 1; return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2; };

export function Explorer({ company, searched = 0 }: { company: Company; searched?: number }) {
  const hasD = company.dependents.length > 0, hasC = company.customers.length > 0;
  const [mode, setMode] = useState<Mode>(company.dependents.length >= company.customers.length ? "dependents" : "customers");
  const edges: Edge[] = mode === "dependents" ? company.dependents : company.customers;
  const [sel, setSel] = useState<string | null>(edges[0]?.ticker ?? null); const [fyPick, setFyPick] = useState<number | null>(null); const [sort, setSort] = useState<"pct" | "name" | "change">("pct");
  useEffect(() => { setSel(edges[0]?.ticker ?? null); setFyPick(null); }, [mode, company.ticker]); // eslint-disable-line react-hooks/exhaustive-deps
  const selected = edges.find((e) => e.ticker === sel) ?? null;
  const sorted = useMemo(() => [...edges].sort((a, b) => sort === "name" ? a.name.localeCompare(b.name) : sort === "change" ? (b.latestPct - b.firstPct) - (a.latestPct - a.firstPct) : b.latestPct - a.latestPct), [edges, sort]);
  if (!hasD && !hasC) return (
    <div className="container-x pt-10">
      <div className="flex flex-wrap items-center gap-2"><span className="num chip chip-brand">{company.ticker}</span>{company.industry && <span className="chip"><span className="h-2 w-2 rounded-full" style={{ background: colorFor(company.industry) }} />{company.industry}</span>}</div>
      <h1 className="mt-3 text-[clamp(2rem,4.2vw,3.2rem)] font-semibold leading-none tracking-[-0.035em]">{company.name}</h1><p className="mt-2 text-sm text-dim">{company.legalName}</p>
      <p className="mt-5 max-w-2xl text-[15px] leading-relaxed text-muted">No relationship with a verified revenue percentage is on file for {company.name}. It appears because other filings name it, shown below.</p>
      <div className="mt-8"><StatusCards name={company.name} ticker={company.ticker} ss={company.status?.asSupplier ?? "not_researched"} cs={company.status?.asCustomer ?? "searched_none"} searched={searched} /></div>
      <DocumentedSection name={company.name} asCustomer={company.documented?.asCustomer ?? []} asSupplier={company.documented?.asSupplier ?? []} />
    </div>);
  const stats = [
    { k: mode === "dependents" ? "Suppliers that depend on it" : "Disclosed customers", v: String(edges.length) },
    { k: "Median share of revenue", v: fmtPct(median(edges.map((e) => e.latestPct))) },
    { k: "At or above 25%", v: String(edges.filter((e) => e.latestPct >= 25).length) },
    { k: "Highest", v: `${fmtPct(Math.max(...edges.map((e) => e.latestPct)))} · ${[...edges].sort((a, b) => b.latestPct - a.latestPct)[0].ticker}` },
  ];
  const pt = selected ? (selected.series.find((s) => s.fy === (fyPick ?? selected.latestFy)) ?? selected.series[selected.series.length - 1]) : null;
  const sentence = selected && pt ? (mode === "dependents" ? `${company.name} accounted for ${fmtPct(pt.pct)} of ${poss(selected.name)} revenue in FY${pt.fy}.` : `${selected.name} accounted for ${fmtPct(pt.pct)} of ${poss(company.name)} revenue in FY${pt.fy}.`) : "";
  const names = selected ? [company.name, selected.name, selected.name.split(" ")[0], company.name.split(" ")[0]] : [];

  return (
    <div className="container-x pt-10">
      <div className="flex flex-wrap items-start justify-between gap-4 animate-rise">
        <div>
          <div className="flex flex-wrap items-center gap-2"><span className="num chip chip-brand">{company.ticker}</span>{company.industry && <span className="chip"><span className="h-2 w-2 rounded-full" style={{ background: colorFor(company.industry) }} />{company.industry}</span>}</div>
          <h1 className="mt-3 text-[clamp(2rem,4.2vw,3.2rem)] font-semibold leading-none tracking-[-0.035em]">{company.name}</h1>
          <p className="mt-2 text-sm text-dim">{company.legalName}</p>
        </div>
        {hasD && hasC && (
          <div className="inline-flex rounded-xl border border-line2 bg-surface p-1" role="tablist" aria-label="Direction">
            {([["dependents", `Who depends on ${company.ticker}`], ["customers", `Who ${company.ticker} depends on`]] as const).map(([m, label]) => (
              <button key={m} role="tab" aria-selected={mode === m} onClick={() => setMode(m)} className={`rounded-lg px-4 py-2 text-sm font-medium transition ${mode === m ? "bg-brand/15 text-brand" : "text-muted hover:text-fg"}`}>{label}</button>))}
          </div>)}
      </div>

      {mode === "dependents" && company.customers.length === 0 && ["none_found", "insufficient", "not_researched"].includes(company.status?.asSupplier ?? "") && <p className="mt-3 inline-block rounded-lg border border-line bg-surface/60 px-3 py-2 text-xs text-muted">{company.name} appears here because {company.dependents.length} other {company.dependents.length === 1 ? "company discloses" : "companies disclose"} it as a major customer. Its own filings are not the source.</p>}
      <p className="mt-5 max-w-3xl text-[15px] leading-relaxed text-muted">
        {mode === "dependents"
          ? <>These {edges.length === 1 ? "company discloses" : `${edges.length} companies disclose`} <b className="text-fg">{company.name}</b> as a major customer in their SEC filings. Each node is a supplier; the closer to the center, the larger the share of <i>its own</i> revenue that comes from {company.name}.</>
          : <>{company.name} discloses {edges.length === 1 ? "this customer" : `these ${edges.length} customers`} as a major source of revenue in its SEC filings. The closer to the center, the larger the share of {poss(company.name)} revenue.</>}
      </p>

      <div className="mt-6 grid grid-cols-2 gap-3 md:grid-cols-4">
        {stats.map((s, i) => (<div key={s.k} className="card px-4 py-3.5 animate-rise" style={{ animationDelay: `${i * 60}ms` }}><div className="text-xs text-dim">{s.k}</div><div className="num mt-1 text-2xl font-semibold tracking-tight">{s.v}</div></div>))}
      </div>

      <div className="mt-6 grid gap-5 lg:grid-cols-[minmax(0,1fr)_400px]">
        <div className="card overflow-hidden">
          <DependencyGraph center={{ ticker: company.ticker, name: company.name }} edges={edges} selected={sel} onSelect={(t) => { setSel(t); setFyPick(null); }} perspective={mode} />
          <div className="flex flex-wrap items-center gap-x-5 gap-y-2 border-t border-line px-5 py-3 text-xs text-dim">
            <span><b className="text-muted">Distance</b> = share of revenue (closer = more dependent)</span><span><b className="text-muted">Size</b> = share</span>
            <span className="inline-flex items-center gap-1.5"><svg width="14" height="14"><circle cx="7" cy="7" r="5.5" fill="none" stroke="#9aa4b8" strokeWidth="1.6" /></svg>text-confirmed</span>
            <span className="inline-flex items-center gap-1.5"><svg width="14" height="14"><circle cx="7" cy="7" r="5.5" fill="none" stroke="#9aa4b8" strokeWidth="1.6" strokeDasharray="3 2.4" /></svg>XBRL tag only</span>
            <span className="ml-auto">Drag nodes · click for the filing evidence</span>
          </div>
        </div>

        <aside className="lg:sticky lg:top-24 lg:self-start" aria-live="polite">
          {selected && pt ? (
            <div className="card p-5 animate-rise" key={selected.ticker}>
              <div className="flex items-start justify-between gap-3">
                <div><div className="flex items-center gap-2"><span className="h-2.5 w-2.5 rounded-full" style={{ background: colorFor(selected.industry) }} /><h2 className="text-lg font-semibold tracking-tight">{selected.name}</h2></div>
                  <div className="mt-0.5 text-xs text-dim"><span className="num">{selected.ticker}</span>{selected.industry ? ` · ${selected.industry}` : ""}</div></div>
                <ConfidenceChip confirmed={pt.confirmed} compact source={selected.source} />
              </div>
              <div className="mt-4 flex items-end gap-3"><div className="num text-5xl font-semibold leading-none tracking-tight text-brand">{fmtPct(pt.pct)}</div><div className="pb-1 text-xs leading-snug text-muted">of revenue<br />FY{pt.fy}{selected.series.length > 1 && <> · <span className={selected.latestPct - selected.firstPct >= 0 ? "text-warn" : "text-ok"}>{pp(selected.latestPct - selected.firstPct)}</span> since FY{selected.firstFy}</>}</div></div>
              <p className="mt-3 text-sm leading-relaxed text-fg/90">{sentence}</p>
              <div className="mt-4 rounded-xl border border-line bg-surface/50 px-2 pt-3 pb-1"><TrendChart series={selected.series} selectedFy={pt.fy} onSelect={setFyPick} color={colorFor(selected.industry)} /></div>
              {selected.series.length === 1 && <p className="mt-2 text-xs text-dim">Only one year at or above the disclosure threshold, so no trend is shown.</p>}
              {selected.series.length > 1 && <p className="mt-2 text-xs text-dim">A missing year usually means the customer fell below the ~10% disclosure threshold, not that the relationship ended.</p>}
              {selected.nameInFiling && ["alias", "prefix"].some((k) => selected.resolution?.includes(k)) && <p className="mt-3 rounded-lg border border-line bg-surface/60 px-3 py-2 text-xs leading-relaxed text-muted">Named in the filing as “{selected.nameInFiling}” and matched to {mode === "dependents" ? company.name : selected.name} ({mode === "dependents" ? company.ticker : selected.ticker}).</p>}
              <div className="mt-4"><EvidenceQuote evidence={pt.evidence} pct={pt.pct} names={names} confirmed={pt.confirmed} /></div>
              {selected.notInNewest && <p className="mt-3 rounded-lg border border-warn/30 bg-warn/5 px-3 py-2 text-xs text-warn">The supplier’s newest filing has no row for this customer (it may be below the threshold or unreadable). Latest year shown: FY{selected.latestFy}.</p>}
              <div className="mt-4 flex flex-wrap gap-2"><SecButton href={selected.filingUrl} /><Link href={`/company/${selected.ticker}/`} className="btn">Explore {selected.ticker} →</Link></div>
            </div>
          ) : (
            <div className="card p-6 text-sm text-muted">Select a company in the graph or table to see its trend and the SEC filing excerpt behind the number.</div>
          )}
        </aside>
      </div>

      <section className="mt-6 card overflow-hidden" aria-label="All relationships">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-line px-5 py-4">
          <h2 className="text-base font-semibold">All {edges.length} relationships</h2>
          <label className="flex items-center gap-2 text-xs text-dim">Sort by <select className="field !w-auto !py-1.5" value={sort} onChange={(e) => setSort(e.target.value as typeof sort)}><option value="pct">Share of revenue</option><option value="change">Change since first year</option><option value="name">Name</option></select></label>
        </div>
        <div className="overflow-x-auto scrollbar-thin"><table className="table-x min-w-[720px]">
          <thead><tr><th>Company</th><th>Industry</th><th>Share of revenue</th><th>FY</th><th>Trend</th><th>Evidence</th></tr></thead>
          <tbody>{sorted.map((e) => (
            <tr key={e.ticker} onClick={() => { setSel(e.ticker); setFyPick(null); window.scrollTo({ top: 0, behavior: "smooth" }); }} className={`cursor-pointer ${e.ticker === sel ? "bg-brand/[0.07]" : ""}`}>
              <td><div className="flex items-center gap-2.5"><span className="h-2 w-2 shrink-0 rounded-full" style={{ background: colorFor(e.industry) }} /><span className="font-medium">{e.name}</span><span className="num text-xs text-dim">{e.ticker}</span></div></td>
              <td className="text-muted">{e.industry ?? "—"}</td>
              <td><div className="flex items-center gap-3"><span className="num w-12 text-right font-medium">{fmtPct(e.latestPct)}</span><div className="h-1.5 w-28 overflow-hidden rounded-full bg-line"><div className="h-full rounded-full" style={{ width: `${Math.min(100, e.latestPct)}%`, background: colorFor(e.industry) }} /></div></div></td>
              <td className="num text-muted">{e.latestFy}</td>
              <td><Sparkline values={e.series.map((s) => s.pct)} color={colorFor(e.industry)} /></td>
              <td><ConfidenceChip confirmed={e.confirmed} compact source={e.source} /></td>
            </tr>))}</tbody></table></div>
      </section>
      <DocumentedSection name={company.name} asCustomer={company.documented?.asCustomer ?? []} asSupplier={company.documented?.asSupplier ?? []} />
      <p className="mt-4 text-xs leading-relaxed text-dim">Shows customers disclosed at roughly 10% of revenue or more, in 10-Ks filed June 2025 to November 2026. It is a partial map, not a complete list of {poss(company.name)} relationships. <Link href="/method/" className="text-brand hover:underline">Coverage and method</Link></p>
    </div>
  );
}
