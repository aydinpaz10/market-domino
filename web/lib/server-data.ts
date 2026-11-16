import fs from "node:fs";
import path from "node:path";
import type { Company, CompanyIdx, Meta, Pair } from "./types";

const DIR = path.join(process.cwd(), "public", "data");
const read = <T,>(f: string): T => JSON.parse(fs.readFileSync(path.join(DIR, f), "utf8")) as T;

/** Meta with safe fallbacks: a stale or partial export must never crash a page (`npm run test:data` fails loudly on a stale export instead). */
export const getMeta = (): Meta => {
  const m = read<Partial<Meta>>("meta.json"); const idx = read<unknown[]>("index.json");
  return { ...(m as Meta), searchable: m.searchable ?? idx.length, indexCompanies: m.indexCompanies ?? idx.length, screened: m.screened as number, listedUniverse: m.listedUniverse as number, filingsSearched: (m.filingsSearched ?? m.annualReportsRead) as number, annualReportsRead: m.annualReportsRead as number,
    documented: m.documented ?? 0, statusCounts: m.statusCounts ?? {} };
};
export const getCompanies = () => read<CompanyIdx[]>("companies.json");
export const getPairs = () => read<Pair[]>("pairs.json");
export const getCompany = (t: string) => read<Company>(`company/${t}.json`);
export const allTickers = () => getCompanies().map((c) => c.t);
