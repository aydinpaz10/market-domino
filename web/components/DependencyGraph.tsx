"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import { forceCollide, forceRadial, forceSimulation, type SimulationNodeDatum } from "d3-force";
import type { Edge } from "@/lib/types";
import { colorFor } from "@/lib/industry";
import { pct as fmtPct } from "@/lib/format";

type N = SimulationNodeDatum & { id: string; edge: Edge; r: number; tr: number; x: number; y: number; ix: number; iy: number };

function build(edges: Edge[], W: number, H: number, small: boolean) {
  const cx = W / 2, cy = H / 2;
  const maxPct = Math.max(...edges.map((e) => e.latestPct), 10); const scaleMax = Math.ceil(maxPct / 10) * 10;
  const maxR = Math.min(W, H) / 2 - (small ? 30 : 44); const minR = Math.min(small ? 70 : 112, maxR * 0.42);
  const rOf = (p: number) => maxR - (p / scaleMax) * (maxR - minR);
  const k = small ? 0.72 : 1; const nodeR = (p: number) => (8 + 16 * Math.sqrt(p / scaleMax)) * k;
  const sorted = [...edges].sort((a, b) => (a.industry ?? "").localeCompare(b.industry ?? "") || b.latestPct - a.latestPct);
  const nodes: N[] = sorted.map((e, i) => {
    const a = (i / sorted.length) * Math.PI * 2 - Math.PI / 2; const tr = rOf(e.latestPct);
    const x = cx + tr * Math.cos(a), y = cy + tr * Math.sin(a);
    return { id: e.ticker, edge: e, r: nodeR(e.latestPct), tr, x, y, ix: x, iy: y };
  });
  const sim = forceSimulation<N>(nodes).alphaDecay(0).velocityDecay(0.5)
    .force("collide", forceCollide<N>((d) => d.r + (small ? 8 : 13)).strength(1))
    .force("radial", forceRadial<N>((d) => d.tr, cx, cy).strength(0.9))
    .force("hold", (alpha) => { for (const n of nodes) { n.vx = (n.vx ?? 0) + (n.ix - n.x) * 0.03 * alpha; n.vy = (n.vy ?? 0) + (n.iy - n.y) * 0.03 * alpha; } });
  sim.stop(); for (let i = 0; i < 320; i++) sim.tick();
  const sx = Math.min(1.75, Math.max(1, (W / 2 - (small ? 36 : 64)) / maxR));
  for (const n of nodes) { n.x = Math.round((cx + (n.x - cx) * sx) * 10) / 10; n.y = Math.round(n.y * 10) / 10; }
  const step = scaleMax <= 20 ? 5 : scaleMax <= 40 ? 10 : scaleMax <= 70 ? 20 : 25;
  const rings: { p: number; r: number }[] = []; for (let p = step; p <= scaleMax; p += step) rings.push({ p, r: rOf(p) });
  return { nodes, cx, cy, rings, scaleMax, sx };
}

export function DependencyGraph({ center, edges, selected, onSelect, perspective, interactive = true, aspect = 0.72, onPreviewClick }: {
  center: { ticker: string; name: string }; edges: Edge[]; selected: string | null; onSelect: (t: string | null) => void;
  perspective: "dependents" | "customers"; interactive?: boolean; aspect?: number; onPreviewClick?: () => void;
}) {
  const wrap = useRef<HTMLDivElement>(null); const svg = useRef<SVGSVGElement>(null);
  const [W, setW] = useState(820); const [mounted, setMounted] = useState(false); const [hover, setHover] = useState<string | null>(null);
  useEffect(() => setMounted(true), []);
  const [drag, setDrag] = useState<Record<string, { x: number; y: number }>>({}); const dragging = useRef<{ id: string; moved: boolean; sx: number; sy: number } | null>(null);
  useEffect(() => { const ro = new ResizeObserver(([e]) => setW(Math.max(300, Math.round(e.contentRect.width)))); if (wrap.current) ro.observe(wrap.current); return () => ro.disconnect(); }, []);
  const small = W < 560; const few = edges.length <= 6; const H = Math.round(Math.max(small ? (few ? 340 : 430) : (few ? 360 : 470), Math.min(640, W * (few ? aspect * 0.7 : aspect))));
  const L = useMemo(() => build(edges, W, H, small), [edges, W, H, small]);
  useEffect(() => setDrag({}), [L]);
  const pos = (n: N) => drag[n.id] ?? { x: n.x, y: n.y };
  const toSvg = (e: React.PointerEvent) => { const r = svg.current!.getBoundingClientRect(); return { x: ((e.clientX - r.left) / r.width) * W, y: ((e.clientY - r.top) / r.height) * H }; };
  const onDown = (e: React.PointerEvent, n: N) => { if (!interactive) return; (e.currentTarget as Element).setPointerCapture(e.pointerId); const p = toSvg(e); dragging.current = { id: n.id, moved: false, sx: p.x, sy: p.y }; };
  const onMove = (e: React.PointerEvent, n: N) => { const d = dragging.current; if (!d || d.id !== n.id) return; const p = toSvg(e); if (Math.hypot(p.x - d.sx, p.y - d.sy) > 4) d.moved = true; if (d.moved) setDrag((s) => ({ ...s, [n.id]: { x: Math.min(W - 12, Math.max(12, p.x)), y: Math.min(H - 12, Math.max(12, p.y)) } })); };
  const onUp = (n: N) => { const d = dragging.current; dragging.current = null; if (d && !d.moved) onSelect(selected === n.id ? null : n.id); };
  const focusId = hover ?? selected; const hovered = L.nodes.find((n) => n.id === hover);
  const hp = hovered ? pos(hovered) : null;

  return (
    <div ref={wrap} className="relative w-full select-none" style={{ height: H }}>
      {mounted && <svg ref={svg} width={W} height={H} viewBox={`0 0 ${W} ${H}`} className="absolute inset-0 touch-none" role="group" aria-label={`Dependency graph for ${center.name}`}
        onClick={(e) => { if (e.target === e.currentTarget && interactive) onSelect(null); }}>
        <defs>
          <radialGradient id="cg" cx="40%" cy="35%" r="75%"><stop offset="0" stopColor="#a9c0ff" /><stop offset="1" stopColor="#6d7dff" /></radialGradient>
          <filter id="glow" x="-60%" y="-60%" width="220%" height="220%"><feGaussianBlur stdDeviation="9" result="b" /><feMerge><feMergeNode in="b" /><feMergeNode in="SourceGraphic" /></feMerge></filter>
        </defs>
        {L.rings.map((r) => (<g key={r.p} aria-hidden="true"><ellipse cx={L.cx} cy={L.cy} rx={r.r * L.sx} ry={r.r} fill="none" stroke="#1c2432" strokeDasharray="2 6" /><text x={L.cx} y={L.cy - r.r - 5} textAnchor="middle" className="num" fontSize="10" fill="#4f5a70">{r.p}%</text></g>))}
        {L.nodes.map((n, i) => {
          const p = pos(n), col = colorFor(n.edge.industry), on = focusId === n.id; const len = Math.round(Math.hypot(p.x - L.cx, p.y - L.cy));
          const dim = focusId && !on ? 0.28 : 1;
          return <line key={`e${n.id}`} x1={L.cx} y1={L.cy} x2={p.x} y2={p.y} stroke={on ? "#9db8ff" : col} strokeOpacity={on ? 0.95 : 0.34 * (dim === 1 ? 1 : 0.7)} strokeWidth={on ? 3 : 1 + 2.2 * Math.sqrt(n.edge.latestPct / L.scaleMax)} className="edge-in" style={{ ["--len" as string]: len, ["--d" as string]: `${i * 14}ms` }} />;
        })}
        <g onClick={onPreviewClick} className={onPreviewClick ? "cursor-pointer" : ""}>
          <circle cx={L.cx} cy={L.cy} r={small ? 28 : 36} fill="url(#cg)" filter="url(#glow)" />
          <text x={L.cx} y={L.cy + 4.5} textAnchor="middle" className="num" fontSize={small ? 11 : 13.5} fontWeight="700" fill="#07090d">{center.ticker}</text>
          <text x={L.cx} y={L.cy + (small ? 28 : 36) + 17} textAnchor="middle" fontSize="12.5" fontWeight="600" fill="#e9edf5">{center.name.length > 26 ? center.name.slice(0, 25) + "…" : center.name}</text>
        </g>
        {L.nodes.map((n, i) => {
          const p = pos(n), col = colorFor(n.edge.industry), on = focusId === n.id, sel = selected === n.id; const dim = focusId && !on ? 0.4 : 1; const showPct = n.r >= (small ? 11 : 14) || on;
          return (
            <g key={n.id} transform={`translate(${p.x} ${p.y})`} className="g-node" opacity={dim} tabIndex={interactive ? 0 : -1} role="button" aria-label={`${n.edge.name}, ${fmtPct(n.edge.latestPct)} of revenue in FY${n.edge.latestFy}`} aria-pressed={sel}
              onPointerEnter={() => interactive && setHover(n.id)} onPointerLeave={() => setHover(null)} onFocus={() => setHover(n.id)} onBlur={() => setHover(null)}
              onPointerDown={(e) => onDown(e, n)} onPointerMove={(e) => onMove(e, n)} onPointerUp={() => onUp(n)} onKeyDown={(e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); onSelect(sel ? null : n.id); } }}>
              <g className="node-in" style={{ ["--d" as string]: `${200 + i * 16}ms` }}>
                {sel && <circle r={n.r + 7} fill="none" stroke="#9db8ff" strokeWidth="1.5" opacity="0.8" />}
                <circle r={n.r} fill={col} fillOpacity={on ? 0.42 : 0.2} stroke={col} strokeWidth={sel ? 3 : 2} strokeDasharray={n.edge.confirmed ? undefined : "3.5 3"} />
                <text y={n.r + (small ? 11 : 13)} textAnchor="middle" className="num" fontSize={small ? 9.5 : 11} fontWeight="650" fill={on ? "#fff" : "#cfd6e4"}>{n.id}</text>
                {showPct && <text y={n.r + (small ? 21 : 25)} textAnchor="middle" className="num" fontSize={small ? 9 : 10.5} fill="#8f9ab0">{fmtPct(n.edge.latestPct)}</text>}
              </g>
            </g>
          );
        })}
      </svg>}
      {hovered && hp && (
        <div className="pointer-events-none absolute z-10 w-56 rounded-xl border border-line2 bg-card/95 p-3 text-xs shadow-xl backdrop-blur" style={{ left: Math.min(Math.max(8, hp.x + 18), W - 232), top: Math.min(Math.max(8, hp.y - 20), H - 110) }}>
          <div className="text-[13px] font-semibold text-fg">{hovered.edge.name}</div>
          <div className="mt-0.5 text-dim">{hovered.edge.industry ?? "Industry not classified"}</div>
          <div className="mt-2 flex items-baseline gap-1.5"><span className="num text-xl font-semibold text-brand">{fmtPct(hovered.edge.latestPct)}</span><span className="text-muted">of {perspective === "dependents" ? hovered.id : center.ticker}’s revenue · FY{hovered.edge.latestFy}</span></div>
          <div className="mt-1.5 text-dim">{hovered.edge.confirmed ? "Text-confirmed in the filing" : "XBRL tag in the filing"} · click for evidence</div>
        </div>
      )}
    </div>
  );
}
