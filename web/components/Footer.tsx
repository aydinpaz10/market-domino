import Link from "next/link";
import { Logo } from "./Logo";

export function Footer() {
  return (
    <footer className="mt-24 border-t border-line">
      <div className="container-x grid gap-10 py-12 md:grid-cols-[1.4fr_1fr_1fr]">
        <div>
          <Logo />
          <p className="mt-4 max-w-sm text-sm leading-relaxed text-muted">Customer dependencies that companies disclose in their SEC 10-K filings, with the filing behind every number.</p>
        </div>
        <div className="text-sm"><div className="mb-3 text-xs uppercase tracking-wider text-dim">Product</div>
          <ul className="space-y-2 text-muted"><li><Link href="/" className="hover:text-fg">Dependency explorer</Link></li><li><Link href="/screener/" className="hover:text-fg">Concentration screener</Link></li><li><Link href="/simulator/" className="hover:text-fg">Shock simulator</Link></li><li><Link href="/leads/" className="hover:text-fg">Unverified leads</Link></li></ul></div>
        <div className="text-sm"><div className="mb-3 text-xs uppercase tracking-wider text-dim">Research</div>
          <ul className="space-y-2 text-muted"><li><Link href="/research/" className="hover:text-fg">Spillover study</Link></li><li><Link href="/method/" className="hover:text-fg">Coverage and method</Link></li></ul></div>
      </div>
      <div className="border-t border-line">
        <p className="container-x py-5 text-xs leading-relaxed text-dim">Market Domino is an independent research project built from public SEC EDGAR filings. It is not investment advice and makes no prediction of any stock’s price. Coverage is partial: only customers a company chose or was required to disclose appear here.</p>
      </div>
    </footer>
  );
}
