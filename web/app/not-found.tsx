import Link from "next/link";
export default function NotFound() {
  return (<div className="container-x py-32 text-center"><div className="eyebrow">404</div><h1 className="h2 mt-3">That page isn’t in the map.</h1><p className="lead mx-auto mt-4 max-w-md">The company or page you asked for isn’t covered. Search the covered companies from the home page.</p><Link href="/" className="btn btn-primary mt-8">Back to the explorer</Link></div>);
}
