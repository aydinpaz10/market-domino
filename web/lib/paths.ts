/** Static data files live in /public/data. When the site is hosted under a sub-path (for example https://user.github.io/market-domino/), set NEXT_PUBLIC_BASE_PATH at build time. */
export const BASE_PATH = process.env.NEXT_PUBLIC_BASE_PATH ?? "";
export const dataUrl = (file: string) => `${BASE_PATH}/data/${file}`;
