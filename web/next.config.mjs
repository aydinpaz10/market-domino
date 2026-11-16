/** Static export: the site is plain HTML/JS/JSON, so it can be hosted for free anywhere and has no server or database. */
const nextConfig = {
  output: "export",
  trailingSlash: true,
  images: { unoptimized: true },
  reactStrictMode: true,
};
export default nextConfig;
