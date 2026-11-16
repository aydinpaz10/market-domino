"use client";
import Link from "next/link";
import { useMemo, useState } from "react";
import type { Pair } from "@/lib/types";
import { colorFor } from "@/lib/industry";
import { csv, download, pct as fmtPct } from "@/lib/format";

export function Simulator({ pairs }: { pairs: Pair[] }) {
  const customers = useMemo(() => { const m = new Map<string, { t: string; name: string; n: number }>(); pairs.forEach((p) => { const c = m.get(p.customer) ?? { t: p.customer, name: p.customerName, n: 0 }; c.n++; m.set(p.customer, c); }); return [...m.values()].sort((a, b) => b.n - a.n); }, [pairs]);
  const [picked, setPicked] = useState<string[]>(["WMT"]); const [cut, setCut] = useState(30); const [q, setQ] = useState("");
  const rows = useMemo(() => {
    const m = new Map<string, { t: string; name: string; industry: string; exposure: number; via: string[]; oldest: number }>();
    pairs.filter((p) => picked.includes(p.customer)).forEach((p) => { const r = m.get(p.supplier) ?? { t: p.supplier, name: p.supplierName, industry: p.industry, exposure: 0, via: [], oldest: 9999 }; r.exposure += p.latestPct; r.via.push(p.customer); r.oldest = Math.min(r.oldest, p.latestFy); m.set(p.supplier, r); });
    return [...m.values()].map((r) => ({ ...r, risk: (r.exposure * cut) / 100 })).sort((a, b) => b.risk - a.risk);
  }, [pairs, picked, cut]);
  const toggle = (t: string) => setPicked((s) => (s.includes(t) ? s.filter((x) => x !== t) : [...s, t]));
  const shown = customers.filter((c) => !q || (c.name + c.t).toLowerCase().includes(q.toLowerCase())).slice(0, q ? 12 : 10);
  const max = Math.max(...rows.map((r) => r.risk), 1);
  const presets: [string, string[], number][] = [["Walmart −30%", ["WMT"], 30], ["Amazon −50%", ["AMZN"], 50], ["Big pharma wholesalers −20%", ["MCK", "CAH", "COR"], 20], ["Home improvement −25%", ["HD", "LOW"], 25]];
  return (
    <div className="container-x grid gap-5 lg:grid-cols-[360px_minmax(0,1fr)]">
      <div className="space-y-4 lg:sticky lg:top-24 lg:self-start">
        <div className="card p-5">
          <div className="flex items-baseline justify-between"><h2 className="font-semibold">Scenario</h2><span className="text-xs text-dim">Hypothetical</span></div>
          <div className="mt-4 text-sm text-muted">Reduction in the customers’ purchases</div>
          <div className="mt-1 flex items-center gap-4"><input type="range" min={0} max={100} step={5} value={cut} onChange={(e) => setCut(+e.target.value)} className="w-full accent-[#7aa2ff]" aria-label="Reduction in purchases" /><span className="num w-14 text-right text-2xl font-semibold text-brand">{cut}%</span></div>
          <div className="mt-5 text-sm text-muted">Quick scenarios</div>
          <div className="mt-2 flex flex-wrap gap-2">{presets.map(([l, p, c]) => (<button key={l} className="chip hover:border-brand/60 hover:text-fg" onClick={() => { setPicked(p); setCut(c); }}>{l}</button>))}</div>
        </div>
        <div className="card p-5">
          <h2 className="font-semibold">Customers affected</h2>
          <div className="mt-3 flex flex-wrap gap-2">{picked.map((t) => (<button key={t} onClick={() => toggle(t)} className="chip chip-brand" aria-label={`Remove ${t}`}>{customers.find((c) => c.t === t)?.name ?? t}<span aria-hidden="true">×</span></button>))}{!picked.length && <span className="text-sm text-dim">Choose at least one customer.</span>}</div>
          <input className="field mt-4" placeholder="Search covered customers" value={q} onChange={(e) => setQ(e.target.value)} aria-label="Search customers" />
          <ul className="mt-2 max-h-64 overflow-auto scrollbar-thin">{shown.map((c) => (<li key={c.t}><button onClick={() => toggle(c.t)} className="flex w-full items-center gap-3 rounded-lg px-2 py-2 text-left text-sm hover:bg-white/[0.04]"><span className={`flex h-4 w-4 items-center justify-center rounded border ${picked.includes(c.t) ? "border-brand bg-brand text-bg" : "border-line2"}`}>{picked.includes(c.t) && "✓"}</span><span className="flex-1">{c.name}</span><span className="num text-xs text-dim">{c.n}</span></button></li>))}</ul>
        </div>
      </div>
      <div>
        <div className="grid grid-cols-3 gap-3">
          <div className="card px-4 py-3.5"><div className="text-xs text-dim">Suppliers exposed</div><div className="num mt-1 text-2xl font-semibold">{rows.length}</div></div>
          <div className="card px-4 py-3.5"><div className="text-xs text-dim">Largest direct hit</div><div className="num mt-1 text-2xl font-semibold text-warn">{rows.length ? fmtPct(rows[0].risk) : "—"}</div><div className="text-xs text-dim">{rows[0]?.name}</div></div>
          <div className="card px-4 py-3.5"><div className="text-xs text-dim">Losing 5%+ of revenue</div><div className="num mt-1 text-2xl font-semibold">{rows.filter((r) => r.risk >= 5).length}</div></div>
        </div>
        <div className="card mt-4 overflow-hidden">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-line px-5 py-4"><div><h2 className="font-semibold">Direct revenue at risk</h2><p className="mt-0.5 text-xs text-dim"><span className="num">at risk = disclosed share × {cut}% cut</span>, summed across selected customers</p></div>
            <button className="btn" onClick={() => download("market-domino-shock.csv", csv(rows.map((r) => ({ ticker: r.t, company: r.name, industry: r.industry, disclosed_exposure_pct: r.exposure, cut_pct: cut, revenue_at_risk_pct: r.risk.toFixed(2), via: r.via.join("|") }))))}>Export CSV</button></div>
          <ul className="max-h-[62vh] overflow-auto scrollbar-thin">{rows.map((r) => (
            <li key={r.t} className="border-b border-line/60 px-5 py-3 last:border-0"><Link href={`/company/${r.t}/`} className="flex items-center gap-4 group">
              <span className="num w-14 shrink-0 text-xs text-brand">{r.t}</span><span className="w-44 shrink-0 truncate text-sm font-medium group-hover:text-brand">{r.name}</span>
              <span className="relative h-6 flex-1 overflow-hidden rounded-md bg-line/50"><span className="absolute inset-y-0 left-0 rounded-md transition-all duration-500" style={{ width: `${(r.risk / max) * 100}%`, background: `linear-gradient(90deg, ${colorFor(r.industry)}55, ${colorFor(r.industry)})` }} /></span>
              <span className="num w-16 text-right text-sm font-semibold">{fmtPct(r.risk)}</span><span className="num hidden w-24 text-right text-xs text-dim md:block">of {fmtPct(r.exposure)} exposed</span></Link></li>))}
            {!rows.length && <li className="p-10 text-center text-sm text-muted">Pick a customer to see which covered suppliers rely on it.</li>}</ul>
        </div>
        <p className="mt-3 text-xs leading-relaxed text-dim">First-order arithmetic only. It uses each supplier’s latest disclosed share, and ignores margins, substitution, pricing and contract terms. Customers below the disclosure threshold are invisible, so real exposure can be higher. Percentages for several customers are added, so affiliated companies could be double counted. This is not a forecast of any company’s results or stock price.</p>
      </div>
    </div>
  );
}
