import type { Metadata } from "next";
import { Documented } from "@/components/Documented";
import { PageHeader } from "@/components/ui";
export const metadata: Metadata = { title: "Documented links", description: "Customer relationships named in SEC filings without a revenue percentage, kept separate from the verified numbers." };
export default function Page() { return (<><PageHeader eyebrow="Documented links" title="Named in a filing, with no number attached.">Customers that companies name in their 10-Ks without disclosing a revenue percentage. Evidence only: no percentages, no calculations.</PageHeader><Documented /></>); }
