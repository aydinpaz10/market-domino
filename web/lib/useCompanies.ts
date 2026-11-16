"use client";
import { useEffect, useState } from "react";
import type { IndexCo } from "./types";

let cache: IndexCo[] | null = null;
let inflight: Promise<IndexCo[]> | null = null;
/** The full search index (every listed company we know about, with aliases and a research status). Loaded once, on first use. */
export function loadCompanies(): Promise<IndexCo[]> {
  if (cache) return Promise.resolve(cache);
  inflight ??= fetch("/data/index.json").then((r) => r.json()).then((d: IndexCo[]) => (cache = d));
  return inflight;
}
export function useCompanies(initial?: IndexCo[]): IndexCo[] {
  const [data, setData] = useState<IndexCo[]>(cache ?? initial ?? []);
  useEffect(() => { loadCompanies().then(setData).catch(() => undefined); }, []);
  return data;
}
export const hasPage = (c: IndexCo) => c.st === "verified" || c.dd > 0 || c.dc > 0;
export const companyHref = (c: IndexCo) => (hasPage(c) ? `/company/${c.t}/` : `/c/?t=${encodeURIComponent(c.t)}`);
