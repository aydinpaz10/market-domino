import fs from "node:fs";
import path from "node:path";
import type { Company, CompanyIdx, Meta, Pair } from "./types";

const DIR = path.join(process.cwd(), "public", "data");
const read = <T,>(f: string): T => JSON.parse(fs.readFileSync(path.join(DIR, f), "utf8")) as T;

export const getMeta = () => read<Meta>("meta.json");
export const getCompanies = () => read<CompanyIdx[]>("companies.json");
export const getPairs = () => read<Pair[]>("pairs.json");
export const getCompany = (t: string) => read<Company>(`company/${t}.json`);
export const allTickers = () => getCompanies().map((c) => c.t);
