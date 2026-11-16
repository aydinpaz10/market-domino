import type { Metadata } from "next";
import { Simulator } from "@/components/Simulator";
import { PageHeader } from "@/components/ui";
import { getPairs } from "@/lib/server-data";
export const metadata: Metadata = { title: "Shock simulator", description: "A hypothetical cut in a customer's purchases and the direct revenue exposure of covered suppliers." };
export default function Page() { return (<><PageHeader eyebrow="Shock simulator" title="If a big customer buys less, who feels it first?">Choose customers and a hypothetical cut. The tool does the arithmetic on disclosed revenue shares, nothing more.</PageHeader><Simulator pairs={getPairs()} /></>); }
