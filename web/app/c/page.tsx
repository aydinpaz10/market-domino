import type { Metadata } from "next";
import { Suspense } from "react";
import { CompanyStatus } from "@/components/CompanyStatus";
export const metadata: Metadata = { title: "Company research status", description: "What Market Domino knows, and does not know, about a listed company's disclosed customer relationships." };
export default function Page() { return (<Suspense fallback={<div className="container-x py-24 text-muted">Loading…</div>}><CompanyStatus /></Suspense>); }
