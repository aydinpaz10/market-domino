import type { Metadata } from "next";
import Link from "next/link";
import { PageHeader } from "@/components/ui";
import { getMeta } from "@/lib/server-data";
export const metadata: Metadata = { title: "Coverage and method", description: "What Market Domino covers, how each number is checked, how accurate it is, what the research statuses mean, and what it cannot tell you." };

const Section = ({ title, children }: { title: string; children: React.ReactNode }) => (<section className="mt-12"><h2 className="text-xl font-semibold tracking-tight">{title}</h2><div className="mt-4 space-y-4 text-[15px] leading-relaxed text-muted">{children}</div></section>);

export default function Page() {
  const m = getMeta();
  const tiers = [
    ["Verified · text-confirmed", "chip-ok", "XBRL tag, plus the customer’s name and the same percentage found together in the filing text", "Reviewed: 29 of 34 correct before fixes; the errors were mostly a fiscal-year labeling bug that is now fixed", "Explorer, screener, simulator"],
    ["Verified · read from text", "chip-ok", "A sentence in the filing text names the customer and gives its share of revenue; the sentence is shown", "Fresh sample 24 of 24, earlier 26 of 30 (pooled 93%)", "Explorer, screener, simulator"],
    ["Verified · XBRL tag", "chip-brand", "Tagged in the filing’s structured data for a named, listed customer; no matching sentence found to display", "Small reviewed sample, all correct", "Explorer, screener, simulator"],
    ["Documented · no percentage", "chip-brand", "A filing names the company as a customer but gives no revenue share we could verify", "Fresh sample 44 of 50 (88%, 95% CI 76 to 94%)", "Company pages and Documented links only; never in calculations"],
    ["Unverified lead", "chip-warn", "Extracted with lower confidence (customer not matched to a listed company, or other rules not met)", "About 73% to 80% correct", "Unverified leads page only"],
  ];
  return (
    <>
      <PageHeader eyebrow="Coverage and method" title="What this covers, and what it can’t tell you.">Plain answers about where the numbers come from, how accurate they are, and what each status on a company page means.</PageHeader>
      <div className="container-x max-w-4xl">
        <div className="grid grid-cols-2 gap-3 md:grid-cols-4">{[[m.relationships, "verified relationships"], [m.documented, "documented links"], [m.searchable.toLocaleString(), "searchable companies"], [m.filingsSearched.toLocaleString(), "annual reports read"]].map(([v, l]) => (<div key={String(l)} className="card px-5 py-4"><div className="num text-3xl font-semibold">{v}</div><div className="mt-1 text-sm text-muted">{l}</div></div>))}</div>

        <Section title="What appears in search">
          <p>Search lists a company only if Market Domino holds <b className="text-fg">at least one verified relationship or one documented named-customer relationship</b> involving it, as supplier or as customer. Companies with no such evidence are researched internally but never shown, so every result has a filing behind it. Unverified leads never make a company searchable.</p>
          <div className="grid grid-cols-3 gap-3"><div className="card px-5 py-4"><div className="num text-3xl font-semibold text-ok">{m.searchable.toLocaleString()}</div><div className="mt-1 text-sm text-muted">companies searchable (have evidence)</div></div>
            <div className="card px-5 py-4"><div className="num text-3xl font-semibold">{m.screened.toLocaleString()}</div><div className="mt-1 text-sm text-muted">companies screened (own annual report read)</div></div>
            <div className="card px-5 py-4"><div className="num text-3xl font-semibold text-muted">{m.listedUniverse.toLocaleString()}</div><div className="mt-1 text-sm text-muted">listed companies in the research universe</div></div></div>
          <p>A company can appear because <i>other</i> companies disclose it. Walmart, for example, is searchable because suppliers name it as a major customer in their filings, even though Walmart’s own annual report names no customers with revenue shares. “Screened” counts annual reports we read ourselves; “searchable” also includes companies found only through other companies’ filings.</p></Section>

        <Section title="Three kinds of evidence, kept apart">
          <div className="card overflow-x-auto"><table className="table-x min-w-[820px]"><thead><tr><th>Level</th><th>How it was established</th><th>Measured accuracy</th><th>Used in</th></tr></thead>
            <tbody>{tiers.map((t) => (<tr key={t[0]}><td><span className={`chip ${t[1]}`}>{t[0]}</span></td><td className="text-muted">{t[2]}</td><td className="text-muted">{t[3]}</td><td className="text-muted">{t[4]}</td></tr>))}</tbody></table></div>
          <p>Only verified relationships feed the explorer’s numbers, the screener and the shock simulator. Documented links never carry a percentage and nothing is calculated from them. Leads are shown only for orientation.</p>
          <p>Accuracy comes from stratified samples checked against the filings by two reviewers: one run by me, one blind (it saw no labels or confidence levels). Both reviewers are AI models, and several samples are small, so treat the figures as strong but unaudited. A 60-item human audit sheet is prepared in the repository and is still pending.</p></Section>

        <Section title="How coverage was widened">
          <ul className="list-disc space-y-2 pl-5 marker:text-dim">
            <li><b className="text-fg">Better name matching.</b> Two thirds of customer names in the structured data had never been matched to a ticker (“Walmart Inc And Its Affiliates”, “Optum Rx”, “Ameri Source Bergen”). A stricter resolver now handles affiliates, subsidiaries and spelling variants, and refuses aggregates and ambiguous names.</li>
            <li><b className="text-fg">Reading the filing text.</b> Many companies name a customer only in prose. A text extractor now reads sentences such as “Walmart accounted for 24% of our revenue”, including multi-year lists and dollar-then-percent forms, and a separate one finds customers named without a percentage.</li>
            <li><b className="text-fg">Customer-centric search.</b> We searched SEC filings for mentions of well-known companies as customers and processed the filers we had missed.</li>
            <li><b className="text-fg">Validated before release.</b> Each new rule was tested on fresh samples that excluded everything already reviewed. Types of error found in review (a vendor mistaken for a customer, app-store payment processing, fiscal-year labels, a customer of a subsidiary) were fixed or excluded.</li></ul></Section>

        <Section title="Known limits">
          <ul className="list-disc space-y-2 pl-5 marker:text-dim">
            <li><b className="text-fg">Only large customers appear.</b> Disclosure starts around 10% of revenue, and many companies anonymize customers. A customer missing here is <i>not</i> zero exposure.</li>
            <li><b className="text-fg">Coverage is partial and we measure it.</b> On an independent benchmark of known supply links, about half are captured as verified relationships, and just over half including documented links. Large companies rarely name customers at all, so most of their relationships can only be found in smaller companies’ filings.</li>
            <li><b className="text-fg">Searchable is not the same as screened.</b> {(m.listedUniverse - m.screened).toLocaleString()} listed companies have not had their own annual report read; they appear only if other companies’ filings name them.</li>
            <li><b className="text-fg">Fiscal-year labels</b> use the period-end year, except 52/53-week years ending in the first days of January, which are labeled with the prior year as companies do.</li>
            <li><b className="text-fg">Gaps in a trend</b> usually mean the customer fell below the threshold that year. {m.notInNewest} relationships have no row in the supplier’s newest filing and are flagged.</li>
            <li>The shock simulator is first-order arithmetic. It is not a forecast and says nothing about stock prices.</li></ul></Section>

        <Section title="What we deliberately do not do">
          <p>Market Domino does not predict stock prices, recommend trades, or claim comprehensive coverage. The <Link href="/research/" className="text-brand hover:underline">spillover study</Link> tests whether earnings news travels along these links and finds no detectable delayed effect.</p></Section>

        <Section title="Sources and reproducibility">
          <p>All data is from public SEC EDGAR filings and every relationship links to its filing. The pipeline, review samples, labels, release gate and reports are in the project repository (<code className="num rounded bg-card2 px-1.5 py-0.5 text-sm">exposure_pilot/</code>); the original interactive research lab is preserved as a Streamlit app.</p></Section>
      </div>
    </>
  );
}
