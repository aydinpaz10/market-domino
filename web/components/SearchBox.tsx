"use client";
import { useEffect, useMemo, useRef, useState } from "react";
import { useRouter } from "next/navigation";
import type { IndexCo } from "@/lib/types";
import { matchedAlias, searchCompanies } from "@/lib/search";
import { companyHref, useCompanies } from "@/lib/useCompanies";

function StatusTag({ c }: { c: IndexCo }) {
  if (c.st === "verified") return <span className="text-ok">{c.d > 0 ? `${c.d} ${c.d === 1 ? "supplier depends" : "suppliers depend"}` : `${c.c} disclosed ${c.c === 1 ? "customer" : "customers"}`}{c.dd + c.dc > 0 ? ` · +${c.dd + c.dc} documented` : ""}</span>;
  if (c.st === "documented") return <span className="text-brand">{c.dd + c.dc} documented {c.dd + c.dc === 1 ? "link" : "links"}</span>;
  if (c.st === "insufficient") return <span className="text-warn">Researched · limited disclosure</span>;
  if (c.st === "none_found") return <span className="text-muted">Researched · none found</span>;
  return <span className="text-dim">Not yet researched</span>;
}

export function SearchBox({ initial, variant = "hero", autoFocus = false, onDone }: { initial?: IndexCo[]; variant?: "hero" | "palette"; autoFocus?: boolean; onDone?: () => void }) {
  const all = useCompanies(initial);
  const router = useRouter();
  const [q, setQ] = useState(""); const [active, setActive] = useState(0); const [open, setOpen] = useState(variant === "palette");
  const ref = useRef<HTMLInputElement>(null); const box = useRef<HTMLDivElement>(null);
  const results = useMemo(() => searchCompanies(all, q, variant === "hero" ? 7 : 9), [all, q, variant]);
  useEffect(() => { if (autoFocus) ref.current?.focus(); }, [autoFocus]);
  useEffect(() => { setActive(0); }, [q]);
  useEffect(() => {
    const h = (e: MouseEvent) => { if (variant === "hero" && box.current && !box.current.contains(e.target as Node)) setOpen(false); };
    document.addEventListener("mousedown", h); return () => document.removeEventListener("mousedown", h);
  }, [variant]);
  const go = (c: IndexCo) => { onDone?.(); router.push(companyHref(c)); };
  const key = (e: React.KeyboardEvent) => {
    if (e.key === "ArrowDown") { e.preventDefault(); setActive((a) => Math.min(a + 1, results.length - 1)); }
    else if (e.key === "ArrowUp") { e.preventDefault(); setActive((a) => Math.max(a - 1, 0)); }
    else if (e.key === "Enter" && results[active]) go(results[active]);
    else if (e.key === "Escape") { setOpen(false); onDone?.(); }
  };
  const hero = variant === "hero";
  return (
    <div ref={box} className="relative w-full">
      <div className={`flex items-center gap-3 rounded-2xl border bg-surface/90 backdrop-blur transition ${hero ? "px-5 py-4 border-line2 focus-within:border-brand focus-within:shadow-glow" : "px-4 py-3.5 border-line2"}`}>
        <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" className="shrink-0 text-dim" aria-hidden="true"><circle cx="11" cy="11" r="7" /><path d="m20 20-3.5-3.5" strokeLinecap="round" /></svg>
        <input ref={ref} value={q} onChange={(e) => { setQ(e.target.value); setOpen(true); }} onFocus={() => setOpen(true)} onKeyDown={key}
          role="combobox" aria-expanded={open} aria-controls="search-results" aria-label="Search a company by name or ticker"
          placeholder="Search a company, e.g. Walmart, Apple, McKesson" className={`w-full bg-transparent outline-none placeholder:text-dim ${hero ? "text-lg" : "text-base"}`} />
        {hero && <span className="chip hidden sm:inline-flex">⌘K anywhere</span>}
      </div>
      {open && (
        <ul id="search-results" role="listbox" className={`${hero ? "absolute z-30 mt-2" : "mt-3"} w-full overflow-hidden rounded-2xl border border-line2 bg-card shadow-2xl shadow-black/60`}>
          {!q && <li className="px-4 pt-3 pb-1 text-xs uppercase tracking-wider text-dim">Most connected companies</li>}
          {results.map((c, i) => (
            <li key={c.t} role="option" aria-selected={i === active}>
              <button onMouseEnter={() => setActive(i)} onClick={() => go(c)} className={`flex w-full items-center gap-3 px-4 py-3 text-left transition ${i === active ? "bg-brand/10" : ""}`}>
                <span className="num w-14 shrink-0 rounded-md border border-line2 bg-surface px-2 py-1 text-center text-xs text-brand">{c.t}</span>
                <span className="min-w-0 flex-1"><span className="block truncate text-[15px] font-medium">{c.n}</span><span className="block truncate text-xs text-dim">{matchedAlias(c, q) ? `Also known as “${matchedAlias(c, q)}”` : (c.i ?? c.l)}</span></span>
                <span className="shrink-0 text-right text-xs"><StatusTag c={c} /></span>
              </button>
            </li>
          ))}
          {!results.length && (
            <li className="px-4 py-5 text-sm text-muted">No listed company matches “{q}”. Try the ticker or the full company name. <a href="/method/" className="text-brand underline">What the statuses mean</a>.</li>
          )}
        </ul>
      )}
    </div>
  );
}
