import type { Metadata } from "next";
import Link from "next/link";
import { PageHeader } from "@/components/ui";
import { getMeta } from "@/lib/server-data";
export const metadata: Metadata = { title: "Coverage and method", description: "What Market Domino covers, how each number is checked, how accurate it is, and what it cannot tell you." };

const Section = ({ title, children }: { title: string; children: React.ReactNode }) => (<section className="mt-12"><h2 className="text-xl font-semibold tracking-tight">{title}</h2><div className="mt-4 space-y-4 text-[15px] leading-relaxed text-muted">{children}</div></section>);

export default function Page() {
  const m = getMeta();
  const tiers = [
    ["Verified · text-confirmed", `${m.textConfirmed} of ${m.relationships} relationships`, "XBRL tag, plus the customer’s name and the same percentage found together in the filing text", "Reviewed items: 13 of 13 correct, and 15 of 15 by a second, independent reviewer", "Explorer, screener, simulator", "chip-ok"],
    ["Verified · XBRL tag", `${m.relationships - m.textConfirmed} of ${m.relationships} relationships`, "Tagged in the filing’s structured data for a named, listed customer; no matching sentence found to display", "Reviewed items were correct (small sample)", "Explorer, screener, simulator", "chip-brand"],
    ["Unverified lead", `${m.candidateRows} rows`, "Tagged for a customer we could not match to a listed company, or read from prose for a listed company", "About 80% and 73% correct in review", "Leads page only", "chip-warn"],
  ];
  return (
    <>
      <PageHeader eyebrow="Coverage and method" title="What this covers, and what it can’t tell you.">Plain answers about where the numbers come from, how accurate they are, and where the map has gaps.</PageHeader>
      <div className="container-x max-w-4xl">
        <div className="grid grid-cols-2 gap-3 md:grid-cols-4">{[[m.suppliers, "suppliers"], [m.customers, "customers"], [m.relationships, "verified relationships"], [m.filings, "SEC filings"]].map(([v, l]) => (<div key={String(l)} className="card px-5 py-4"><div className="num text-3xl font-semibold">{v}</div><div className="mt-1 text-sm text-muted">{l}</div></div>))}</div>

        <Section title="What is in the data">
          <p>Customer dependencies that companies reported in annual reports (10-Ks) on SEC EDGAR, filed {m.dataThrough.replace("10-K filings filed ", "")}. Each row says: this supplier disclosed that this named customer accounted for this percentage of the supplier’s revenue in this fiscal year. Rows are restricted to total-company, annual, revenue-based figures where the customer matches a listed company.</p>
          <p>We searched about 3,470 filers using SEC full-text search, then parsed each filing’s inline XBRL. Only companies that disclosed a named customer above the reporting threshold appear.</p></Section>

        <Section title="Evidence confidence">
          <div className="card overflow-x-auto"><table className="table-x min-w-[760px]"><thead><tr><th>Level</th><th>Size</th><th>How it was established</th><th>Measured accuracy</th><th>Used in</th></tr></thead>
            <tbody>{tiers.map((t) => (<tr key={t[0]}><td><span className={`chip ${t[5]}`}>{t[0]}</span></td><td className="num text-muted">{t[1]}</td><td className="text-muted">{t[2]}</td><td className="text-muted">{t[3]}</td><td className="text-muted">{t[4]}</td></tr>))}</tbody></table></div>
          <p>Accuracy figures come from stratified samples checked against the filings by two reviewers: one run by me, one blind (it saw no labels or confidence levels). Both reviewers were AI models, so the numbers are strong but unaudited, and the verified-tier samples are small (13 to 15 items, lower confidence bound near 77%). A human spot-check is still pending.</p></Section>

        <Section title="Known limits">
          <ul className="list-disc space-y-2 pl-5 marker:text-dim">
            <li><b className="text-fg">Only large customers appear.</b> Disclosure starts around 10% of revenue, and many companies anonymize customers (“Customer A”). A customer missing here is <i>not</i> zero exposure.</li>
            <li><b className="text-fg">Coverage is partial.</b> On an independent benchmark of 99 supply links, the broader pipeline recovered about 65%, and this verified set is narrower. Some well-known relationships are not here.</li>
            <li><b className="text-fg">Gaps in a trend</b> usually mean the customer fell below the threshold that year, not that the relationship ended.</li>
            <li><b className="text-fg">Fiscal year</b> is the year of the period-end date, so retailers with January year-ends show the later year.</li>
            <li><b className="text-fg">Private and foreign customers</b> are excluded when they cannot be matched to a listed ticker.</li>
            <li><b className="text-fg">{`${m.notInNewest} relationships`}</b> have no row in the supplier’s newest filing (below the threshold or an unreadable figure); the explorer flags them.</li>
            <li>The shock simulator is first-order arithmetic. It is not a forecast and says nothing about stock prices.</li></ul></Section>

        <Section title="What we deliberately do not do">
          <p>Market Domino does not predict stock prices, recommend trades, or claim comprehensive coverage. The <Link href="/research/" className="text-brand hover:underline">spillover study</Link> tests whether earnings news travels along these links and finds no detectable delayed effect.</p></Section>

        <Section title="Sources and reproducibility">
          <p>All data is from public SEC EDGAR filings; every relationship links to its filing. The full pipeline, review samples, labels and reports are in the project repository (<code className="num rounded bg-card2 px-1.5 py-0.5 text-sm">exposure_pilot/</code>), and the original interactive research lab is preserved as a Streamlit app.</p></Section>
      </div>
    </>
  );
}
