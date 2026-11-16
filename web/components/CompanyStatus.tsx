"use client";
import Link from "next/link";
import { useSearchParams } from "next/navigation";
import { useEffect, useState } from "react";
import type { Meta } from "@/lib/types";
import { useCompanies } from "@/lib/useCompanies";
import { StatusCards } from "./StatusCards";
import { SearchBox } from "./SearchBox";

/** Page for a listed company that has no verified or documented relationships: says honestly why, instead of an empty result. */
export function CompanyStatus() {
  const t = (useSearchParams().get("t") ?? "").toUpperCase(); const all = useCompanies(); const [meta, setMeta] = useState<Meta | null>(null);
  useEffect(() => { fetch("/data/meta.json").then((r) => r.json()).then(setMeta).catch(() => undefined); }, []);
  const c = all.find((x) => x.t === t);
  if (!all.length) return <div className="container-x py-24 text-muted">Loading…</div>;
  if (!c) return (<div className="container-x py-20"><h1 className="h2">We don’t recognize “{t}”.</h1><p className="lead mt-3 max-w-xl">Try the ticker or the company’s full name.</p><div className="mt-8 max-w-xl"><SearchBox /></div></div>);
  return (
    <div className="container-x pt-10">
      <div className="flex flex-wrap items-center gap-2"><span className="num chip chip-brand">{c.t}</span>{c.i && <span className="chip">{c.i}</span>}</div>
      <h1 className="mt-3 text-[clamp(2rem,4.2vw,3.2rem)] font-semibold leading-none tracking-[-0.035em]">{c.n}</h1><p className="mt-2 text-sm text-dim">{c.l}</p>
      <p className="mt-5 max-w-2xl text-[15px] leading-relaxed text-muted">No verified or documented relationships for {c.n} are in Market Domino yet. Here is what we know about why.</p>
      <div className="mt-8"><StatusCards name={c.n} ticker={c.t} ss={c.ss} cs={c.cs} searched={meta?.filingsSearched ?? 0} /></div>
      <div className="mt-10 max-w-xl"><div className="mb-3 text-sm text-muted">Search another company</div><SearchBox /></div>
      <p className="mt-10 max-w-3xl text-xs leading-relaxed text-dim">Large companies usually do not name individual customers or suppliers with revenue shares in their annual reports. Relationships that involve them are typically found in the filings of the smaller companies they buy from or sell to. <Link href="/method/" className="text-brand hover:underline">Coverage and method</Link></p>
    </div>
  );
}
