"use client";
import { useEffect, useState } from "react";
import type { CompanyIdx } from "./types";

let cache: CompanyIdx[] | null = null;
let inflight: Promise<CompanyIdx[]> | null = null;
export function loadCompanies(): Promise<CompanyIdx[]> {
  if (cache) return Promise.resolve(cache);
  inflight ??= fetch("/data/companies.json").then((r) => r.json()).then((d: CompanyIdx[]) => (cache = d));
  return inflight;
}
export function useCompanies(initial?: CompanyIdx[]): CompanyIdx[] {
  const [data, setData] = useState<CompanyIdx[]>(initial ?? cache ?? []);
  useEffect(() => { if (!data.length) loadCompanies().then(setData).catch(() => undefined); }, [data.length]);
  return data;
}
