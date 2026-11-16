export type Point = { fy: number; pct: number; confirmed: boolean; evidence: string };
export type Edge = {
  ticker: string; name: string; legalName: string; industry: string | null;
  latestFy: number; latestPct: number; firstFy: number; firstPct: number; years: number;
  confirmed: boolean; filingUrl: string; notInNewest: boolean; series: Point[];
};
export type Company = { ticker: string; name: string; legalName: string; industry: string | null; dependents: Edge[]; customers: Edge[] };
export type CompanyIdx = { t: string; n: string; l: string; i: string | null; d: number; c: number; top: number };
export type Pair = {
  supplier: string; supplierName: string; industry: string; customer: string; customerName: string;
  latestFy: number; latestPct: number; firstFy: number; firstPct: number; years: number;
  confirmed: boolean; filingUrl: string; filingFy: number; notInNewest: boolean; trend: [number, number][];
};
export type Meta = {
  suppliers: number; customers: number; relationships: number; pairYears: number; filings: number; textConfirmed: number;
  companies: number; candidateRows: number; candidateSuppliers: number; eventStudyLinks: number; medianPct: number; over25: number; notInNewest: number;
  fyRange: [number, number]; dataThrough: string; industries: string[];
};
export type Lead = {
  supplier: string; supplierName: string; customer: string; customerTicker: string | null; fy: number; pct: number;
  method: string; measuredPrecision: string; evidence: string; filingUrl: string;
};
export type FamilyRow = { mode: "s2c" | "c2s"; window: string; n: number; slope_bp: number; t: number; p: number; p_holm: number };
export type Research = {
  results: { primary: { n: number; pairs: number; firms: number; dates: number; slope_bp: number; t: number; p: number; ci_lo_bp: number; ci_hi_bp: number };
             family: FamilyRow[]; placebo: { random_reactor: number; random_day: number }; n_events_total: number };
  links: { supplier: string; customer: string; supplierName: string; customerName: string; filingDate: string; period: string; quote: string; url: string; sourceFiler: string; tested: boolean }[];
};
