import type { Metadata } from "next";
import fs from "node:fs"; import path from "node:path";
import { ResearchView } from "@/components/ResearchView";
import { PageHeader } from "@/components/ui";
import type { Research } from "@/lib/types";
export const metadata: Metadata = { title: "Spillover study", description: "Does earnings news travel along disclosed supply links? A pre-registered event study with a clean null result." };
export default function Page() { const d = JSON.parse(fs.readFileSync(path.join(process.cwd(), "public", "data", "research.json"), "utf8")) as Research; return (<><PageHeader eyebrow="Spillover study" title="Does earnings news travel along supply links?">An event study over {d.links.length} supplier-customer links drawn from SEC filings. The honest answer is mostly no.</PageHeader><ResearchView data={d} /></>); }
