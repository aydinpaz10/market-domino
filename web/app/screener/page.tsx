import type { Metadata } from "next";
import { Screener } from "@/components/Screener";
import { PageHeader } from "@/components/ui";
import { getMeta, getPairs } from "@/lib/server-data";
export const metadata: Metadata = { title: "Concentration screener", description: "Rank suppliers by customer concentration and customers by how many companies depend on them." };
export default function Page() { const m = getMeta(); return (<><PageHeader eyebrow="Concentration screener" title="Where does the revenue concentrate?">Rank covered suppliers by their largest disclosed customer, or flip the view to see which customers the most companies lean on.</PageHeader><Screener pairs={getPairs()} industries={m.industries} /></>); }
