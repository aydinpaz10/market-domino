import type { Metadata } from "next";
import { Leads } from "@/components/Leads";
import { PageHeader } from "@/components/ui";
export const metadata: Metadata = { title: "Unverified leads", description: "Customer relationships extracted from SEC filings with lower confidence, kept separate from the verified set." };
export default function Page() { return (<><PageHeader eyebrow="Unverified leads" title="Leads worth a look, not data to rely on.">Relationships we extracted but could not fully check. Kept apart from the verified set so they can never contaminate it.</PageHeader><Leads /></>); }
