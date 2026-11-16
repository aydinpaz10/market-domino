"use client";
import { useEffect, useRef, useState } from "react";
import { area, curveMonotoneX, line } from "d3-shape";
import type { Point } from "@/lib/types";
import { highlightParts, pct as fmtPct } from "@/lib/format";

/** Count-up number. The real value is always in the server HTML (crawlers, no-JS and screen readers see it); the animation only replays it visually after mount. */
export function AnimatedNumber({ value, decimals = 0, suffix = "" }: { value: number; decimals?: number; suffix?: string }) {
  const [v, setV] = useState(value); const ref = useRef<HTMLSpanElement>(null);
  useEffect(() => {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    let raf = 0; let started = false; setV(0);
    const run = () => { const t0 = performance.now(); const tick = (t: number) => { const k = Math.min(1, (t - t0) / 1100); setV(value * (1 - Math.pow(1 - k, 3))); if (k < 1) raf = requestAnimationFrame(tick); }; raf = requestAnimationFrame(tick); };
    const io = new IntersectionObserver((es) => { if (es[0].isIntersecting && !started) { started = true; run(); } }, { threshold: 0.4 });
    if (ref.current) io.observe(ref.current);
    return () => { io.disconnect(); cancelAnimationFrame(raf); setV(value); };
  }, [value]);
  const text = `${v.toFixed(decimals)}${suffix}`;
  return <span ref={ref} className="tnum"><span className="sr-only">{value.toFixed(decimals)}{suffix}</span><span aria-hidden="true">{text}</span></span>;
}

export function ConfidenceChip({ confirmed, compact = false, source }: { confirmed: boolean; compact?: boolean; source?: string }) {
  if (source === "v2t") return <span className="chip chip-ok" title="The percentage was read from a sentence in the filing text that names the customer. That sentence is shown as evidence."><span className="h-1.5 w-1.5 rounded-full bg-ok" />{compact ? "Read from text" : "Verified · read from text"}</span>;
  return confirmed
    ? <span className="chip chip-ok" title="The customer's name and this percentage were found together in the filing text."><span className="h-1.5 w-1.5 rounded-full bg-ok" />{compact ? "Text-confirmed" : "Verified · text-confirmed"}</span>
    : <span className="chip chip-brand" title="Reported in the filing's structured XBRL data. No matching passage was found in the text to display."><span className="h-1.5 w-1.5 rounded-full border border-brand" />{compact ? "XBRL tag" : "Verified · XBRL tag"}</span>;
}

export function Sparkline({ values, color = "#7aa2ff", w = 64, h = 22 }: { values: number[]; color?: string; w?: number; h?: number }) {
  if (values.length < 2) return <span className="num text-xs text-dim">1 yr</span>;
  const max = Math.max(...values, 1), min = Math.min(...values, 0); const x = (i: number) => 2 + (i * (w - 4)) / (values.length - 1); const y = (v: number) => h - 3 - ((v - min) / (max - min || 1)) * (h - 6);
  const d = line<number>().x((_, i) => x(i)).y((v) => y(v)).curve(curveMonotoneX).digits(2)(values) ?? "";
  return <svg width={w} height={h} aria-hidden="true"><path d={d} fill="none" stroke={color} strokeWidth="1.6" strokeLinecap="round" /><circle cx={x(values.length - 1)} cy={y(values[values.length - 1])} r="2.4" fill={color} /></svg>;
}

export function TrendChart({ series, selectedFy, onSelect, color = "#7aa2ff" }: { series: Point[]; selectedFy: number; onSelect: (fy: number) => void; color?: string }) {
  const W = 320, H = 150, L = 34, R = 28, T = 16, B = 28, IN = 18;
  const max = Math.max(10, Math.ceil(Math.max(...series.map((s) => s.pct)) / 10) * 10);
  const xs = (i: number) => (series.length === 1 ? (L + W - R) / 2 : L + IN + (i * (W - L - R - IN)) / (series.length - 1)); const ys = (v: number) => H - B - (v / max) * (H - B - T);
  const r2 = (v: number) => Math.round(v * 100) / 100;   // fixed precision: identical SVG attributes on server and client
  const pts = series.map((s, i) => [r2(xs(i)), r2(ys(s.pct))] as [number, number]);
  const ln = line().curve(curveMonotoneX).digits(2)(pts) ?? ""; const ar = area<[number, number]>().x((p) => p[0]).y0(H - B).y1((p) => p[1]).curve(curveMonotoneX).digits(2)(pts) ?? "";
  const ticks = [0, max / 2, max];
  return (
    <svg viewBox={`0 0 ${W} ${H}`} className="w-full" role="img" aria-label={`Share of revenue by fiscal year: ${series.map((s) => `FY${s.fy} ${s.pct}%`).join(", ")}`}>
      <defs><linearGradient id="tg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stopColor={color} stopOpacity="0.32" /><stop offset="1" stopColor={color} stopOpacity="0" /></linearGradient></defs>
      {ticks.map((t) => <g key={t}><line x1={L} x2={W - R} y1={ys(t)} y2={ys(t)} stroke="#1c2432" strokeDasharray="3 4" /><text x={L - 6} y={ys(t) + 3.5} textAnchor="end" className="num" fontSize="9.5" fill="#6b768c">{t}%</text></g>)}
      {series.length > 1 && <><path d={ar} fill="url(#tg)" /><path d={ln} fill="none" stroke={color} strokeWidth="2.2" strokeLinecap="round" /></>}
      {series.map((s, i) => { const sel = s.fy === selectedFy; return (
        <g key={s.fy} onClick={() => onSelect(s.fy)} className="cursor-pointer" tabIndex={0} role="button" aria-label={`FY${s.fy}: ${s.pct}% of revenue`} onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") onSelect(s.fy); }}>
          <circle cx={pts[i][0]} cy={pts[i][1]} r="14" fill="transparent" />
          <circle cx={pts[i][0]} cy={pts[i][1]} r={sel ? 6.5 : 4.5} fill={sel ? color : "#0c1018"} stroke={color} strokeWidth="2" />
          <text x={pts[i][0]} y={pts[i][1] - 11} textAnchor="middle" className="num" fontSize="10.5" fontWeight={sel ? 700 : 500} fill={sel ? "#e9edf5" : "#9aa4b8"}>{fmtPct(s.pct)}</text>
          <text x={pts[i][0]} y={H - 9} textAnchor="middle" className="num" fontSize="10" fill={sel ? "#e9edf5" : "#6b768c"}>FY{s.fy}</text>
        </g>); })}
    </svg>
  );
}

export function EvidenceQuote({ evidence, pct, names, confirmed }: { evidence: string; pct: number; names: string[]; confirmed: boolean }) {
  if (!evidence) return (
    <div className="rounded-xl border border-dashed border-line2 bg-surface/60 p-4 text-sm leading-relaxed text-muted">
      <span className="font-medium text-fg">No excerpt to show.</span> This figure comes from the filing’s structured XBRL data (a tagged number in the filing itself). We could not match a sentence in the text, so check it on the filing page.
    </div>);
  const parts = highlightParts(evidence, pct, names);
  return (
    <figure className="rounded-xl border border-line bg-surface/70 p-4">
      <blockquote className="text-[13.5px] leading-[1.7] text-muted">… {parts.map((p, i) => p.hit ? <mark key={i} className="evid">{p.t}</mark> : <span key={i}>{p.t}</span>)} …</blockquote>
      <figcaption className="mt-3 flex items-center gap-2 text-xs text-dim">Excerpt from the company’s 10-K{confirmed ? " · name and percentage found together" : ""}</figcaption>
    </figure>
  );
}

export function SecButton({ href, label = "Open filing on SEC.gov" }: { href: string; label?: string }) {
  return <a className="btn btn-primary" href={href} target="_blank" rel="noopener noreferrer">{label}<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4"><path d="M7 17 17 7M8 7h9v9" strokeLinecap="round" strokeLinejoin="round" /></svg></a>;
}

export function PageHeader({ eyebrow, title, children }: { eyebrow: string; title: string; children?: React.ReactNode }) {
  return (<div className="container-x pt-14 pb-8"><div className="eyebrow">{eyebrow}</div><h1 className="h2 mt-3 max-w-3xl !text-[clamp(2rem,4vw,3rem)]">{title}</h1>{children && <p className="lead mt-4 max-w-2xl">{children}</p>}</div>);
}
