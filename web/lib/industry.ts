export const INDUSTRY_COLOR: Record<string, string> = {
  "Chemicals & pharma": "#c58cff", "Electronics & semiconductors": "#6ea8ff", "Autos & aerospace": "#ffb86b", "Finance & real estate": "#5ee0c1",
  "Industrial manufacturing": "#9fb0ff", "Food & consumer goods": "#ff8fa3", "Transportation": "#f6d365", "Mining & energy": "#ff9f6b",
  "Retail": "#ff7eb6", "Telecom & media": "#7de3ff", "Instruments & medical devices": "#b6e36b", "Software & IT": "#8ea2ff", "Agriculture": "#9be37a",
  "Wholesale": "#e9a3ff", "Business services": "#7ad7c0", "Services & healthcare": "#f5a0c8", "Materials & paper": "#c9b38a", "Utilities": "#a5d6ff",
  "Construction": "#d8b4a0", "Other manufacturing": "#c3c9d6", "Other": "#c3c9d6", "Unknown": "#8b94a8",
};
export const colorFor = (i: string | null | undefined) => (i && INDUSTRY_COLOR[i]) || "#7aa2ff";
