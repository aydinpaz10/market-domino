export type Point = { fy: number; pct: number; confirmed: boolean; evidence: string };
export type Edge = {
  ticker: string; name: string; legalName: string; industry: string | null;
  latestFy: number; latestPct: number; firstFy: number; firstPct: number; years: number;
  confirmed: boolean; filingUrl: string; notInNewest: boolean; series: Point[];
  source?: "v1" | "v2" | "v2t"; nameInFiling?: string; resolution?: string;
};
export type DocEdge = { ticker: string; name: string; legalName: string; cue: string; fy: number; evidence: string; filingUrl: string; nameInFiling: string };
export type Doc = { supplier: string; supplierName: string; customer: string; customerName: string; nameInFiling: string; cue: string; fy: number; evidence: string; filingUrl: string };
export type RoleStatus = "verified" | "documented" | "insufficient" | "none_found" | "not_researched" | "searched_none";
export type Company = { ticker: string; name: string; legalName: string; industry: string | null; dependents: Edge[]; customers: Edge[];
  documented?: { asCustomer: DocEdge[]; asSupplier: DocEdge[] }; status?: { asSupplier: RoleStatus; asCustomer: RoleStatus } };
export type IndexCo = { t: string; n: string; l: string; i: string | null; d: number; c: number; dd: number; dc: number; top: number; st: "verified" | "documented" | "insufficient" | "none_found" | "not_researched"; ss: RoleStatus; cs: RoleStatus; p: 0 | 1; a: string[] };
export type CompanyIdx = IndexCo;
export type Pair = {
  supplier: string; supplierName: string; industry: string; customer: string; customerName: string;
  latestFy: number; latestPct: number; firstFy: number; firstPct: number; years: number;
  confirmed: boolean; filingUrl: string; filingFy: number; notInNewest: boolean; trend: [number, number][]; source?: string;
};
export type Meta = {
  suppliers: number; customers: number; relationships: number; pairYears: number; filings: number; textConfirmed: number;
  companies: number; candidateRows: number; candidateSuppliers: number; eventStudyLinks: number; medianPct: number; over25: number; notInNewest: number; searchable: number; screened: number; listedUniverse: number; verifiedCompanies: number; companiesInBothRoles: number; documentedCompanies: number; documentedOnlyCompanies: number; leadPairs: number; annualReportsRead: number; textReadPairs: number; documented: number; documentedSuppliers: number; documentedCustomers: number; indexCompanies: number; filingsSearched: number; v2Included: boolean; v2Pairs: number; statusCounts: Record<string, number>;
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
