export const pct = (v: number, d = 1) => `${v.toFixed(d).replace(/\.0$/, "")}%`;
export const pp = (v: number) => `${v >= 0 ? "+" : "−"}${Math.abs(v).toFixed(1)} pp`;
export const fy = (y: number) => `FY${y}`;

/** Wrap occurrences of the percentage (and optional name tokens) in the filing excerpt so the supporting text stands out. */
export function highlightParts(text: string, percent: number, names: string[] = []): { t: string; hit: boolean }[] {
  const forms = new Set<string>(percent >= 0 ? [percent.toFixed(1), percent.toFixed(1).replace(/\.0$/, ""), String(Math.round(percent))] : []);
  const pctRx = [...forms].map((f) => `(?<![\\d.])${f.replace(".", "\\.")}(?:\\.0+)?\\s?(?:%|percent)`);
  const nameRx = names.filter((n) => n.length >= 4).map((n) => n.replace(/[.*+?^${}()|[\]\\]/g, "\\$&"));
  if (!pctRx.length && !nameRx.length) return [{ t: text, hit: false }];
  const rx = new RegExp([...pctRx, ...nameRx].join("|"), "gi");
  const out: { t: string; hit: boolean }[] = []; let last = 0; let m: RegExpExecArray | null;
  while ((m = rx.exec(text))) { if (m.index > last) out.push({ t: text.slice(last, m.index), hit: false }); out.push({ t: m[0], hit: true }); last = m.index + m[0].length; if (m[0].length === 0) rx.lastIndex++; }
  if (last < text.length) out.push({ t: text.slice(last), hit: false });
  return out;
}

export function csv(rows: Record<string, unknown>[]): string {
  if (!rows.length) return "";
  const cols = Object.keys(rows[0]); const esc = (v: unknown) => { const s = String(v ?? ""); return /[",\n]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s; };
  return [cols.join(","), ...rows.map((r) => cols.map((c) => esc(r[c])).join(","))].join("\n");
}
export function download(name: string, text: string) {
  const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([text], { type: "text/csv" })); a.download = name; a.click(); URL.revokeObjectURL(a.href);
}

export const poss = (n: string) => (/s$/i.test(n) ? `${n}’` : `${n}’s`);

/** Integer with thousands separators. Fixed "en-US" so the server and every browser render identical text (a locale mismatch would break hydration); undefined-safe so stale data cannot crash a page. */
export const num = (v: number | null | undefined) => (typeof v === "number" && Number.isFinite(v) ? v.toLocaleString("en-US") : "—");
