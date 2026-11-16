"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useEffect, useState } from "react";
import { Logo } from "./Logo";
import { SearchBox } from "./SearchBox";

const LINKS = [
  { href: "/", label: "Explorer" },
  { href: "/screener/", label: "Screener" },
  { href: "/simulator/", label: "Shock simulator" },
  { href: "/documented/", label: "Documented links" },
  { href: "/leads/", label: "Unverified leads" },
  { href: "/research/", label: "Spillover study" },
  { href: "/method/", label: "Method" },
];

export function Nav() {
  const path = usePathname(); const [pal, setPal] = useState(false); const [menu, setMenu] = useState(false);
  useEffect(() => {
    const h = (e: KeyboardEvent) => { if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") { e.preventDefault(); setPal((p) => !p); } if (e.key === "Escape") setPal(false); };
    window.addEventListener("keydown", h); return () => window.removeEventListener("keydown", h);
  }, []);
  useEffect(() => { setMenu(false); setPal(false); }, [path]);
  const active = (h: string) => (h === "/" ? path === "/" || path.startsWith("/company") : path.startsWith(h));
  return (
    <>
      <header className="sticky top-0 z-40 border-b border-line/80 bg-bg/75 backdrop-blur-xl">
        <div className="container-x flex h-16 items-center gap-6">
          <Link href="/" aria-label="Market Domino home" className="shrink-0 whitespace-nowrap"><Logo /></Link>
          <nav className="ml-4 hidden items-center gap-0.5 xl:flex" aria-label="Primary">
            {LINKS.map((l) => (
              <Link key={l.href} href={l.href} className={`whitespace-nowrap rounded-lg px-2.5 py-2 text-[13.5px] transition ${active(l.href) ? "bg-white/[0.06] text-fg" : "text-muted hover:text-fg"}`}>{l.label}</Link>
            ))}
          </nav>
          <div className="ml-auto flex items-center gap-2">
            <button onClick={() => setPal(true)} className="btn !py-2 text-muted" aria-label="Search companies (Command K)">
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><circle cx="11" cy="11" r="7" /><path d="m20 20-3.5-3.5" strokeLinecap="round" /></svg>
              <span className="hidden sm:inline">Search</span><kbd className="num hidden rounded border border-line2 px-1.5 text-[11px] text-dim sm:inline">⌘K</kbd>
            </button>
            <button onClick={() => setMenu((m) => !m)} className="btn !px-3 xl:hidden" aria-label="Menu" aria-expanded={menu}>
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M4 7h16M4 12h16M4 17h16" strokeLinecap="round" /></svg>
            </button>
          </div>
        </div>
        {menu && (
          <nav className="border-t border-line xl:hidden" aria-label="Mobile">
            <div className="container-x flex flex-col py-2">{LINKS.map((l) => <Link key={l.href} href={l.href} className={`rounded-lg px-3 py-3 text-[15px] ${active(l.href) ? "text-fg" : "text-muted"}`}>{l.label}</Link>)}</div>
          </nav>
        )}
      </header>
      {pal && (
        <div className="fixed inset-0 z-50 flex items-start justify-center bg-black/60 px-4 pt-[12vh] backdrop-blur-sm" onMouseDown={(e) => { if (e.target === e.currentTarget) setPal(false); }} role="dialog" aria-modal="true" aria-label="Search">
          <div className="w-full max-w-xl"><SearchBox variant="palette" autoFocus onDone={() => setPal(false)} /></div>
        </div>
      )}
    </>
  );
}
