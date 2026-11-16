"""Fiscal-year label: the period-end year, except 52/53-week years that end in the first days of January, which companies name for the prior calendar year
(for example a year ended January 2, 2026 is 'fiscal 2025'). Found through the blind review (Exelixis, Flowers Foods)."""
import pandas as pd
def fy_label(period_end, fallback=None):
    try: d = pd.to_datetime(period_end)
    except Exception: return fallback
    if pd.isna(d): return fallback
    return int(d.year - 1) if (d.month == 1 and d.day <= 7) else int(d.year)
