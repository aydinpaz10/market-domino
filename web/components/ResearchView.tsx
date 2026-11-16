"use client";
import { useMemo, useState } from "react";
import { num } from "@/lib/format";
import type { FamilyRow, Research } from "@/lib/types";
import { SecButton } from "./ui";

const WIN: Record<string, string> = { d0: "Same day", d1: "Next day", d1_5: "Days +1 to +5", d1_10: "Days +1 to +10" };
const MODE: Record<string, string> = { s2c: "Supplier news → customer stock", c2s: "Customer news → supplier stock" };

function Forest({ rows }: { rows: FamilyRow[] }) {
  const W = 760, rowH = 40, L = 250, R = 30, T = 28; const H = T + rows.length * rowH + 34;
  const ci = rows.map((r) => { const se = Math.abs(r.slope_bp / r.t); return [r.slope_bp - 1.96 * se, r.slope_bp + 1.96 * se] as const; });
  const lim = Math.ceil(Math.max(...ci.flat().map(Math.abs)) / 5) * 5; const x = (v: number) => Math.round((L + ((v + lim) / (2 * lim)) * (W - L - R)) * 100) / 100;
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label="Estimated effect in basis points per one standard deviation of news, with 95% intervals">
      {[-lim, -lim / 2, 0, lim / 2, lim].map((t) => <g key={t}><line x1={x(t)} x2={x(t)} y1={T - 8} y2={H - 30} stroke={t === 0 ? "#3a4960" : "#1c2432"} strokeDasharray={t === 0 ? undefined : "3 5"} /><text x={x(t)} y={H - 12} textAnchor="middle" className="num" fontSize="11" fill="#6b768c">{t > 0 ? `+${t}` : t}</text></g>)}
      {rows.map((r, i) => { const y = T + i * rowH + rowH / 2; const sig = r.p_holm < 0.05; const prim = r.mode === "s2c" && r.window === "d1_5"; const col = sig ? "#3ddc97" : prim ? "#7aa2ff" : "#8a94a8";
        return (<g key={r.mode + r.window}>
          <text x={L - 14} y={y - 3} textAnchor="end" fontSize="12.5" fill="#e9edf5" fontWeight={prim ? 650 : 500}>{WIN[r.window]}</text><text x={L - 14} y={y + 12} textAnchor="end" fontSize="10.5" fill="#6b768c">{MODE[r.mode]}{prim ? " · primary test" : ""}</text>
          <line x1={x(ci[i][0])} x2={x(ci[i][1])} y1={y} y2={y} stroke={col} strokeWidth="3" strokeLinecap="round" opacity="0.55" /><circle cx={x(r.slope_bp)} cy={y} r="6" fill={col} />
          <text x={x(ci[i][1]) + 8} y={y + 4} className="num" fontSize="11" fill="#9aa4b8">{r.slope_bp > 0 ? "+" : ""}{r.slope_bp.toFixed(1)} bp{sig ? " ✓" : ""}</text></g>); })}
      <text x={x(0)} y={12} textAnchor="middle" fontSize="11" fill="#6b768c">0 = no effect</text>
    </svg>
  );
}

export function ResearchView({ data }: { data: Research }) {
  const { results: R, links } = data; const P = R.primary; const [q, setQ] = useState(""); const [open, setOpen] = useState<string | null>(null);
  const rows = useMemo(() => [...R.family].sort((a, b) => (a.mode === b.mode ? 0 : a.mode === "s2c" ? -1 : 1)), [R.family]);
  const shown = links.filter((l) => !q || (l.supplierName + l.customerName + l.supplier + l.customer).toLowerCase().includes(q.toLowerCase()));
  const cards = [{ v: `${P.slope_bp.toFixed(1)} bp`, l: "Delayed effect, days +1 to +5", s: `95% interval ${P.ci_lo_bp.toFixed(1)} to ${P.ci_hi_bp.toFixed(1)} bp, p = ${P.p.toFixed(2)}` }, { v: num(R.n_events_total), l: "Link-announcement observations", s: `${num(P.n)} in the primary test` },
    { v: `${links.length}`, l: "Supply links from SEC filings", s: `${links.filter((l) => l.tested).length} tested` }, { v: `${R.placebo.random_reactor.toFixed(2)} / ${R.placebo.random_day.toFixed(2)}`, l: "Placebo p-values", s: "random partner / random day" }];
  return (
    <div className="container-x">
      <div className="grid grid-cols-2 gap-3 md:grid-cols-4">{cards.map((c) => (<div key={c.l} className="card px-5 py-4"><div className="num text-2xl font-semibold tracking-tight text-brand">{c.v}</div><div className="mt-1 text-sm">{c.l}</div><div className="mt-0.5 text-xs text-dim">{c.s}</div></div>))}</div>
      <div className="mt-6 grid gap-5 lg:grid-cols-[1fr_1.2fr]">
        <div className="card p-6"><h2 className="text-lg font-semibold">The question</h2>
          <p className="mt-3 text-[15px] leading-relaxed text-muted">When a supplier reports earnings, does the stock of the customer it depends on keep moving in the days that follow, and vice versa? If markets were slow to price these links, an effect would appear <i>after</i> the announcement day.</p>
          <h2 className="mt-6 text-lg font-semibold">What we found</h2>
          <ul className="mt-3 space-y-3 text-[15px] leading-relaxed text-muted">
            <li><b className="text-fg">No detectable delayed effect.</b> The primary test is {P.slope_bp.toFixed(1)} bp per one-standard-deviation surprise, and effects larger than about 5 bp are ruled out.</li>
            <li><b className="text-fg">Same-day co-movement is real but small</b> (about +3.8 bp one way and +8.6 bp the other) and survives multiple-testing correction. It happens on the announcement day, so it is observed after the fact, not a trading signal.</li>
            <li><b className="text-fg">A null result is still a result.</b> The data can rule out large effects, not small ones.</li></ul>
          <p className="mt-5 rounded-xl border border-line bg-surface/60 p-4 text-xs leading-relaxed text-dim">This is a statistical test of a research question. It does not predict any stock’s price, and no trading strategy, costs or implementation were tested. Per-event return data is not published here; the interactive research lab (Streamlit) in the repository reproduces it locally.</p></div>
        <div className="card p-6"><h2 className="text-lg font-semibold">Estimated effects</h2><p className="mt-1 text-xs text-dim">Basis points of abnormal return per 1 standard deviation of earnings surprise, with approximate 95% intervals (from each estimate’s t-statistic). ✓ = survives Holm correction for 8 tests.</p><div className="mt-4"><Forest rows={rows} /></div></div>
      </div>
      <div className="mt-6 card overflow-hidden"><div className="flex flex-wrap items-center justify-between gap-3 border-b border-line px-5 py-4"><div><h2 className="text-lg font-semibold">The {links.length} supply links, each with its filing</h2><p className="mt-0.5 text-xs text-dim">Named supplier → customer relationships quoted from SEC filings. {links.filter((l) => !l.tested).length} links are shown but could not be tested and are excluded from the statistics.</p></div><input className="field !w-64" placeholder="Search a company" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search links" /></div>
        <ul className="max-h-[60vh] overflow-auto scrollbar-thin">{shown.map((l) => { const k = `${l.supplier}>${l.customer}`; return (
          <li key={k} className="border-b border-line/60 last:border-0"><button className="flex w-full items-center gap-4 px-5 py-3 text-left hover:bg-white/[0.03]" onClick={() => setOpen(open === k ? null : k)} aria-expanded={open === k}>
            <span className="num w-28 shrink-0 text-xs text-brand">{l.supplier} → {l.customer}</span><span className="flex-1 truncate text-sm">{l.supplierName} supplies {l.customerName}</span><span className={`chip ${l.tested ? "chip-ok" : ""}`}>{l.tested ? "In the test" : "Not tested"}</span><span className="text-dim">{open === k ? "−" : "+"}</span></button>
            {open === k && <div className="grid gap-3 px-5 pb-5 md:grid-cols-[1fr_auto] md:items-start"><blockquote className="rounded-xl border border-line bg-surface/70 p-4 text-[13.5px] leading-[1.7] text-muted">… {l.quote} …<div className="mt-2 text-xs text-dim">10-K for the period ending {l.period}, filed {l.filingDate} by {l.sourceFiler}</div></blockquote><SecButton href={l.url} /></div>}</li>); })}</ul></div>
    </div>
  );
}
