import type { Metadata } from "next";
import { Explorer } from "@/components/Explorer";
import { allTickers, getCompany, getMeta } from "@/lib/server-data";

export const dynamicParams = false;
export function generateStaticParams() { return allTickers().map((ticker) => ({ ticker })); }
export async function generateMetadata({ params }: { params: Promise<{ ticker: string }> }): Promise<Metadata> {
  const { ticker } = await params; const c = getCompany(ticker);
  return { title: `${c.name} (${c.ticker}) dependency map`, description: `Customer relationships disclosed in SEC filings that involve ${c.name}, with revenue percentages, trends and filing evidence.` };
}
export default async function Page({ params }: { params: Promise<{ ticker: string }> }) {
  const { ticker } = await params; return <Explorer company={getCompany(ticker)} searched={getMeta().annualReportsRead} />;
}
