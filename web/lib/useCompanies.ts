"use client";
import { dataUrl } from "./paths";
import { useEffect, useState } from "react";
import type { IndexCo } from "./types";

let cache: IndexCo[] | null = null;
let inflight: Promise<IndexCo[]> | null = null;
/** The public search index: only companies with at least one verified or documented relationship, with aliases. Loaded once, on first use. */
export function loadCompanies(): Promise<IndexCo[]> {
  if (cache) return Promise.resolve(cache);
  inflight ??= fetch(dataUrl("index.json")).then((r) => r.json()).then((d: IndexCo[]) => (cache = d));
  return inflight;
}
export function useCompanies(initial?: IndexCo[]): IndexCo[] {
  const [data, setData] = useState<IndexCo[]>(cache ?? initial ?? []);
  useEffect(() => { loadCompanies().then(setData).catch(() => undefined); }, []);
  return data;
}
export const companyHref = (c: IndexCo) => `/company/${c.t}/`;
