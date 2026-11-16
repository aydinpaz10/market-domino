import Link from "next/link";
import type { RoleStatus } from "@/lib/types";

const SUPPLIER: Record<string, { tone: string; title: string; body: (n: string) => string }> = {
  verified: { tone: "text-ok", title: "Verified relationships", body: (n) => `${n} discloses customers that appear in the verified set.` },
  documented: { tone: "text-brand", title: "Documented relationships only", body: (n) => `${n} names customers in its filing, but not with a revenue percentage we could verify.` },
  insufficient: { tone: "text-warn", title: "Researched: limited disclosure", body: (n) => `${n} reports customer concentration, but does not name the customers (for example “Customer A”) or the names could not be matched to a listed company. We do not show anonymous relationships.` },
  none_found: { tone: "text-muted", title: "Researched: no relationships found", body: (n) => `We processed ${n}’s latest annual report and found no disclosure naming a customer with a revenue share. That usually means no single customer is large enough to be reported, not that it has no customers.` },
  not_researched: { tone: "text-dim", title: "Not yet researched", body: (n) => `We have not processed ${n}’s filings yet. Nothing here means nothing is known to us, not that there is nothing to find.` },
};
const CUSTOMER: Record<string, { tone: string; title: string; body: (n: string, k: number) => string }> = {
  verified: { tone: "text-ok", title: "Verified relationships", body: (n) => `Other companies disclose ${n} as a major customer in the verified set.` },
  documented: { tone: "text-brand", title: "Documented relationships only", body: (n) => `Other companies name ${n} as a customer, but without a revenue percentage we could verify.` },
  searched_none: { tone: "text-muted", title: "No supplier disclosures found", body: (n, k) => `We searched ${k.toLocaleString()} annual reports from other companies for disclosures naming ${n} as a customer and found none. The search is partial, so this does not rule out suppliers that depend on ${n}.` },
};

export function StatusCards({ name, ticker, ss, cs, searched }: { name: string; ticker: string; ss: RoleStatus; cs: RoleStatus; searched: number }) {
  const a = SUPPLIER[ss] ?? SUPPLIER.not_researched, b = CUSTOMER[cs] ?? CUSTOMER.searched_none;
  return (
    <div className="grid gap-4 md:grid-cols-2">
      <div className="card p-6"><div className="text-xs uppercase tracking-wider text-dim">Who does {name} depend on?</div><div className={`mt-2 text-lg font-semibold ${a.tone}`}>{a.title}</div><p className="mt-2 text-sm leading-relaxed text-muted">{a.body(name)}</p>
        <a className="mt-4 inline-block text-sm text-brand hover:underline" href={`https://www.sec.gov/cgi-bin/browse-edgar?action=getcompany&CIK=${encodeURIComponent(ticker)}&type=10-K&dateb=&owner=include&count=10`} target="_blank" rel="noopener noreferrer">Read {ticker}’s filings on SEC.gov ↗</a></div>
      <div className="card p-6"><div className="text-xs uppercase tracking-wider text-dim">Who depends on {name}?</div><div className={`mt-2 text-lg font-semibold ${b.tone}`}>{b.title}</div><p className="mt-2 text-sm leading-relaxed text-muted">{b.body(name, searched)}</p>
        <Link className="mt-4 inline-block text-sm text-brand hover:underline" href="/method/">What these statuses mean →</Link></div>
    </div>
  );
}
