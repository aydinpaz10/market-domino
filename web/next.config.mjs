/** Static export: the site is plain HTML/JS/JSON, so it can be hosted for free anywhere and has no server or database. */
const nextConfig = {
  output: "export",
  trailingSlash: true,
  // Optional sub-path hosting (e.g. GitHub Pages project sites): NEXT_PUBLIC_BASE_PATH=/market-domino npm run build
  ...(process.env.NEXT_PUBLIC_BASE_PATH ? { basePath: process.env.NEXT_PUBLIC_BASE_PATH } : {}),
  images: { unoptimized: true },
  reactStrictMode: true,
  agentRules: false,   // do not auto-generate AGENTS.md files in the project
};
export default nextConfig;
