"use client";
import Link from "next/link";
import type { Company, CompanyIdx, Meta } from "@/lib/types";
import { colorFor } from "@/lib/industry";
import { pct as fmtPct, num } from "@/lib/format";
import { DependencyGraph } from "./DependencyGraph";
import { SearchBox } from "./SearchBox";
import { AnimatedNumber, ConfidenceChip, EvidenceQuote, SecButton } from "./ui";

const FEATURES = [
  { href: "/", title: "Dependency explorer", body: "Pick a company and see which suppliers depend on it as a major customer, how much of their revenue it represents, and how that moved over the years.", icon: "M12 3v4m0 10v4M3 12h4m10 0h4M7.5 7.5l2 2m5 5 2 2m0-9-2 2m-5 5-2 2" },
  { href: "/screener/", title: "Concentration screener", body: "Rank suppliers by how concentrated their disclosed revenue is, or rank customers by how many companies lean on them.", icon: "M4 6h16M7 12h10M10 18h4" },
  { href: "/simulator/", title: "Shock simulator", body: "Apply a hypothetical cut in a customer’s purchases and see each supplier’s direct revenue exposure. First-order arithmetic, clearly labeled.", icon: "M3 17l5-6 4 3 8-10M16 4h4v4" },
  { href: "/research/", title: "Spillover study", body: "Our statistical test of whether earnings news travels along these supply links. Spoiler: no delayed effect we can detect.", icon: "M4 19V9m5 10V5m5 14v-7m5 7V8" },
];
const STEPS = [
  { n: "01", t: "Read the filing", d: "Annual reports (10-Ks) filed on SEC EDGAR from June 2025 to November 2026, found with SEC full-text search." },
  { n: "02", t: "Extract the figure", d: "A customer’s share of revenue is read from the filing’s structured XBRL tags, tied to a named customer and a fiscal year." },
  { n: "03", t: "Check it in the text", d: "We look for the customer’s name and the same percentage together in the filing’s prose. Every number keeps a link back to the filing." },
];

export function Home({ meta, companies, preview, featured, example }: { meta: Meta; companies: CompanyIdx[]; preview: Company; featured: CompanyIdx[]; example: { company: string; supplier: string; supplierName: string; fy: number; pct: number; confirmed: boolean; evidence: string; url: string } }) {
  const metrics = [
    { v: meta.relationships, l: "Verified relationships" }, { v: meta.verifiedCompanies, l: "Companies with verified relationships" },
    { v: meta.documented, l: "Documented links (no percentage)" }, { v: meta.searchable, l: "Searchable companies" },
  ];

  return (
    <>
      <section className="relative z-20">
        <div className="pointer-events-none absolute inset-0 overflow-hidden" aria-hidden="true">
          <div className="grid-bg absolute inset-0 opacity-70" />
          <div className="absolute -top-40 left-1/2 h-[520px] w-[920px] -translate-x-1/2 rounded-full bg-brand/15 blur-[120px]" />
        </div>
        <div className="container-x relative grid items-center gap-10 pb-16 pt-16 lg:grid-cols-[1.05fr_1fr] lg:pt-24">
          <div className="animate-rise">
            <span className="chip chip-brand">Built from SEC filings · every number traceable</span>
            <h1 className="h1 mt-6">Who depends on <span className="bg-gradient-to-r from-brand to-brand2 bg-clip-text text-transparent">this company?</span></h1>
            <p className="lead mt-6 max-w-xl">Market Domino maps the customer relationships companies disclose in their SEC filings: how much of a supplier’s revenue comes from one customer, how that changed over time, and the exact filing behind each figure.</p>
            <div className="mt-8 max-w-xl"><SearchBox initial={companies} /></div>
            <div className="mt-4 flex flex-wrap items-center gap-2 text-sm text-dim"><span>Try</span>{featured.slice(0, 5).map((c) => <Link key={c.t} href={`/company/${c.t}/`} className="chip hover:border-brand/60 hover:text-fg">{c.n}</Link>)}</div>
          </div>
          <Link href={`/company/${preview.ticker}/`} className="card card-hover relative block overflow-hidden animate-rise" style={{ animationDelay: "120ms" }} aria-label={`Open the ${preview.name} dependency map`}>
            <div className="flex items-center justify-between px-5 pt-4 text-xs text-dim"><span className="inline-flex items-center gap-2"><span className="h-1.5 w-1.5 animate-pulse rounded-full bg-ok" />Live example · real filings</span><span>{preview.name} · {preview.dependents.length} suppliers →</span></div>
            <div className="pointer-events-none"><DependencyGraph center={{ ticker: preview.ticker, name: preview.name }} edges={preview.dependents} selected={null} onSelect={() => undefined} perspective="dependents" interactive={false} aspect={0.78} /></div>
          </Link>
        </div>
      </section>

      <section className="container-x" aria-label="Coverage at a glance">
        <div className="card grid grid-cols-2 divide-line md:grid-cols-4 md:divide-x">
          {metrics.map((m) => (<div key={m.l} className="px-6 py-6"><div className="text-4xl font-semibold tracking-tight"><AnimatedNumber value={m.v} /></div><div className="mt-1 text-sm text-muted">{m.l}</div></div>))}
        </div>
        <p className="mt-3 text-xs leading-relaxed text-dim">{meta.relationships} verified supplier-to-customer relationships across {meta.verifiedCompanies} companies ({meta.textConfirmed} with the figure confirmed in the filing text), backed by {meta.filings} SEC filings. Kept separately: <Link className="text-brand hover:underline" href="/documented/">{meta.documented} documented links</Link> (named customers, no percentage) and <Link className="text-brand hover:underline" href="/leads/">{meta.leadPairs} unverified lead pairs</Link>. Search lists the {meta.searchable} companies with at least one verified or documented relationship. We have screened {num(meta.screened)} of {num(meta.listedUniverse)} listed companies by reading their own annual reports.</p>
      </section>

      <section className="container-x mt-24">
        <div className="eyebrow">What you can do</div><h2 className="h2 mt-3 max-w-2xl">From a single company to a map of who leans on whom.</h2>
        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {FEATURES.map((f, i) => (
            <Link key={f.title} href={f.href} className="card card-hover group flex flex-col p-6 animate-rise" style={{ animationDelay: `${i * 70}ms` }}>
              <span className="flex h-11 w-11 items-center justify-center rounded-xl border border-line2 bg-brand/10 text-brand"><svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round"><path d={f.icon} /></svg></span>
              <h3 className="mt-5 text-lg font-semibold tracking-tight">{f.title}</h3><p className="mt-2 flex-1 text-sm leading-relaxed text-muted">{f.body}</p>
              <span className="mt-5 text-sm font-medium text-brand">Open <span className="inline-block transition group-hover:translate-x-1">→</span></span>
            </Link>))}
        </div>
      </section>

      <section className="container-x mt-24 grid items-center gap-10 lg:grid-cols-[1fr_1.1fr]">
        <div>
          <div className="eyebrow">Evidence, not assertions</div><h2 className="h2 mt-3">Click any number. See the sentence it came from.</h2>
          <p className="lead mt-4 max-w-md">Each relationship links to the company’s own filing on SEC.gov. Where the name and percentage appear together in the text, we show the excerpt with the figure highlighted.</p>
          <ol className="mt-8 space-y-5">{STEPS.map((s) => (<li key={s.n} className="flex gap-4"><span className="num mt-0.5 text-sm text-brand">{s.n}</span><div><div className="font-medium">{s.t}</div><div className="mt-1 text-sm leading-relaxed text-muted">{s.d}</div></div></li>))}</ol>
        </div>
        <div className="card p-6">
          <div className="flex flex-wrap items-center justify-between gap-2"><div><div className="text-xs text-dim">{example.company} → {example.supplierName}</div><div className="mt-1 flex items-baseline gap-2"><span className="num text-4xl font-semibold text-brand">{fmtPct(example.pct)}</span><span className="text-sm text-muted">of {example.supplierName}’s revenue · FY{example.fy}</span></div></div><ConfidenceChip confirmed={example.confirmed} /></div>
          <div className="mt-5"><EvidenceQuote evidence={example.evidence} pct={example.pct} names={[example.company, example.supplierName.split(" ")[0]]} confirmed={example.confirmed} /></div>
          <div className="mt-5 flex flex-wrap gap-2"><SecButton href={example.url} /><Link href={`/company/${example.supplier}/`} className="btn">Explore {example.supplier} →</Link></div>
        </div>
      </section>

      <section className="container-x mt-24">
        <div className="eyebrow">Start exploring</div><h2 className="h2 mt-3">Most connected companies</h2>
        <div className="mt-8 grid gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {featured.map((c) => (
            <Link key={c.t} href={`/company/${c.t}/`} className="card card-hover flex items-center gap-4 px-5 py-4">
              <span className="num flex h-11 w-14 shrink-0 items-center justify-center rounded-lg border border-line2 bg-surface text-sm text-brand">{c.t}</span>
              <span className="min-w-0 flex-1"><span className="block truncate font-medium">{c.n}</span><span className="block text-xs text-dim">{c.d > 0 ? `${c.d} suppliers depend on it` : `${c.c} disclosed customers`} · up to {fmtPct(c.top, 0)}</span></span>
              <span className="text-dim">→</span>
            </Link>))}
        </div>
      </section>

      <section className="container-x mt-24">
        <div className="card relative overflow-hidden p-8 md:p-10">
          <div className="pointer-events-none absolute -right-24 -top-24 h-72 w-72 rounded-full bg-brand2/10 blur-3xl" aria-hidden="true" />
          <div className="eyebrow">Know the limits</div><h2 className="h2 mt-3 max-w-xl">A partial map, drawn honestly.</h2>
          <div className="mt-8 grid gap-6 md:grid-cols-3">
            {[["Only large customers appear", "Companies disclose customers above roughly 10% of revenue, and many are anonymized. A missing customer is not zero exposure."],
              ["Coverage is partial", `${meta.suppliers} suppliers are in the verified set. We searched thousands of filings, but a company not listed here may simply not be covered.`],
              ["Three kinds of evidence, kept apart", "Verified percentages feed the charts and tools. Documented links name a customer without a number. Leads are extractions we only partly trust. They never mix."]].map(([t, d]) => (
              <div key={t}><div className="font-medium">{t}</div><p className="mt-2 text-sm leading-relaxed text-muted">{d}</p></div>))}
          </div>
          <Link href="/method/" className="btn mt-8">Read the coverage and method →</Link>
        </div>
      </section>
    </>
  );
}
