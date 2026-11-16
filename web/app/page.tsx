import { Home } from "@/components/Home";
import { getCompanies, getCompany, getMeta } from "@/lib/server-data";

export default function Page() {
  const meta = getMeta(); const companies = getCompanies();
  const featured = [...companies].filter((c) => c.d >= 2 || c.c >= 4).sort((a, b) => b.d + b.c - (a.d + a.c)).slice(0, 9);
  const wmt = getCompany("WMT"); const top = wmt.dependents.find((d) => d.confirmed && d.series[d.series.length - 1].evidence) ?? wmt.dependents[0];
  const pt = top.series[top.series.length - 1];
  return <Home meta={meta} companies={companies} preview={wmt} featured={featured}
    example={{ company: wmt.name, supplier: top.ticker, supplierName: top.name, fy: pt.fy, pct: pt.pct, confirmed: pt.confirmed, evidence: pt.evidence, url: top.filingUrl }} />;
}
