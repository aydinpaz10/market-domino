"""Extract customer/supplier concentration facts from an inline-XBRL 10-K and corroborate them against the visible text."""
import re, html, gzip, json, os, time, threading, pathlib, requests
UA = {"User-Agent": "MarketDominoResearch " + os.environ.get("SEC_CONTACT_EMAIL", "unset")}
RAW = pathlib.Path("exposure_pilot/data/raw"); RAW.mkdir(parents=True, exist_ok=True)
_lock = threading.Lock(); _last = [0.0]
def throttled_get(url, **kw):
    with _lock:
        wait = 0.17 - (time.time() - _last[0]); _last[0] = time.time() + max(0, wait)
    if wait > 0: time.sleep(wait)
    for i in range(3):
        try:
            r = requests.get(url, headers=UA, timeout=90, **kw)
            if r.status_code == 200: return r
            if r.status_code in (403, 429): time.sleep(5 * (i + 1))
        except Exception: time.sleep(2)
    return None
CTX = re.compile(r"<xbrli:context\b[^>]*\bid=\"([^\"]+)\"[^>]*>(.*?)</xbrli:context>", re.S)
MEM = re.compile(r"<xbrldi:explicitMember[^>]*dimension=\"([^\"]+)\"[^>]*>\s*([^<\s]+)\s*</xbrldi:explicitMember>")
FACT = re.compile(r"<ix:nonFraction\b([^>]*)>(.*?)</ix:nonFraction>", re.S)
ATTR = re.compile(r"([\w:\-]+)=\"([^\"]*)\"")
GENERIC = re.compile(r"(CustomerConcentrationRisk|SupplierConcentrationRisk|ConcentrationRiskByType|Revenue|Sales|AccountsReceivable|CostOfGoods|Purchases|Product|Segment|Geographic|Domain)", re.I)
ANON = re.compile(r"^(Customer|Client|Distributor|Licensee|Partner|Supplier|Vendor|Account|Channel|Reseller|Direct)?(?:[A-Z]|One|Two|Three|Four|Five|Six|\d+|I{1,3})$")
ANON_WORDS = re.compile(r"(Largest|Top|Major|Significant|Other|All|Remaining|Single|Ten|Two|Three|Four|Five|Several|Certain|Unnamed)", re.I)
GOV = re.compile(r"(Government|USG|Department|DoD|Federal|Military|Army|Navy|AirForce|NASA|Medicare|Medicaid|Agency)", re.I)
REVENUE_BENCH = re.compile(r"(Revenue|Sales)", re.I)
def decode(member):
    local = member.split(":", 1)[-1]; local = re.sub(r"Member$", "", local)
    words = re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", " ", local).strip()
    return local, words
GEN_TOK = set("one two three four five six seven eight nine ten no none customer customers client clients minimum maximum us u s non domestic international foreign region regions other others all remaining largest top major significant single certain several unnamed distributor distributors reseller resellers oem oems retailer retailers partner partners channel direct indirect end user users product products a b c d e f g h i ii iii iv v total aggregate first second third fourth fifth united states america canada europe asia china japan country countries individual individually named related party parties number concentration risk managed care commercial retail wholesale payer payor payers payors contract contracts materials time fixed price commerce sector public private manufacturers patient patients residential remodel repair construction investment trust real estate company businesses business pharma pharmaceutical strategic third party operator licensee supplier suppliers new existing large small medium sized enterprise enterprises sale sales service services revenue contractor contractors and or of than over the plasma".split())
def classify(local, words=""):
    toks = [t.lower() for t in re.split(r"[^A-Za-z0-9]+", words or local) if t]
    if toks and all(t in GEN_TOK or t.isdigit() for t in toks) and not GOV.search(local): return "anonymous"
    return classify0(local)
def classify0(local):
    if ANON.match(local) or (ANON_WORDS.search(local) and re.search(r"Customer|Client|Account|Distributor|Supplier|Vendor|Concentration", local, re.I)) or local in ("Customer", "Supplier", "Distributor"): return "anonymous"
    if GOV.search(local): return "government"
    return "named"
def parse_value(txt, attrs):
    t = re.sub(r"<[^>]+>", "", txt); t = html.unescape(t).replace(",", "").replace("\xa0", " ").strip()
    if "dash" in attrs.get("format", "").lower() or t in ("-", "—", "–", ""): return None
    try: v = float(re.sub(r"[^\d.\-]", "", t))
    except ValueError: return None
    if attrs.get("sign") == "-": v = -v
    return v, int(attrs.get("scale", "0") or 0)
def to_percent(v, scale):
    if scale == -2: return v, None
    if scale == 0: return (v, "scale0_ambiguous") if v > 1 or v == 0 else (v * 100, "scale0_ambiguous")
    return v * (10 ** scale) * 100, "odd_scale"
def visible_text(doc):
    doc = re.sub(r"<ix:header>.*?</ix:header>", " ", doc, flags=re.S); doc = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", doc, flags=re.S)
    t = html.unescape(re.sub(r"<[^>]+>", " ", doc)); return re.sub(r"\s+", " ", t)
SUFFIX = re.compile(r"\b(Inc|Incorporated|Corp|Corporation|Company|Co|Ltd|Limited|LLC|LP|PLC|Holdings|Group|The|NV|SA|AG|Technologies|Technology)\b\.?", re.I)
def name_phrases(words):
    base = re.sub(r"\s+", " ", SUFFIX.sub(" ", words)).strip(); toks = base.split()
    out = [base] if base else []
    if len(toks) > 1 and len(toks[0]) >= 4: out.append(toks[0])
    return out
def corroborate(text, words, pct):
    for ph in name_phrases(words):
        if len(ph) < 3: continue
        pr = (str(int(round(pct))) if abs(pct - round(pct)) < 0.05 else f"{pct:.1f}".rstrip("0").rstrip("."))
        num = re.compile(rf"(?<![\d.]){re.escape(pr)}(?:\.0+)?\s?(?:%|percent)", re.I); first = None
        rx = re.compile(r"\\s?".join(re.escape(t) for t in ph.split()), re.I)
        for m in rx.finditer(text):
            w = text[max(0, m.start() - 280): m.end() + 420]
            if first is None: first = w
            if num.search(w): return "confirmed", w
    return "structured_only", ""
def extract(adsh, cik, doc, use_cache=True):
    p = RAW / f"{int(cik)}_{adsh}.html.gz"
    if use_cache and p.exists(): txt = gzip.decompress(p.read_bytes()).decode("utf-8", "replace")
    else:
        r = throttled_get(f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{adsh.replace('-', '')}/{doc}")
        if r is None: return None
        txt = r.text; p.write_bytes(gzip.compress(txt.encode("utf-8")))
    ctx = {}
    for cid, body in CTX.findall(txt):
        s = re.search(r"<xbrli:startDate>([^<]+)", body); e = re.search(r"<xbrli:endDate>([^<]+)", body)
        ctx[cid] = dict(start=s.group(1).strip() if s else None, end=e.group(1).strip() if e else None, dims=dict(MEM.findall(body)))
    rows = []; vt = None
    for attrs_s, inner in FACT.findall(txt):
        a = dict(ATTR.findall(attrs_s)); name = a.get("name", "")
        if not name.endswith("ConcentrationRiskPercentage") and not name.endswith("ConcentrationRiskPercentage1"): continue
        c = ctx.get(a.get("contextRef")); pv = parse_value(inner, a)
        if not c or pv is None or not c["start"]: continue
        dims = c["dims"]; types = " ".join(dims.values())
        kind = "customer" if "CustomerConcentrationRisk" in types else "supplier" if "SupplierConcentrationRisk" in types else None
        if kind is None: continue
        want = ("Customer", "Major", "Counterpart") if kind == "customer" else ("Supplier", "Vendor", "Counterpart")
        named = [(ax, m) for ax, m in dims.items() if not GENERIC.search(m.split(":", 1)[-1]) and any(w in ax for w in want) and "Concentration" not in ax]
        if not named: continue
        bench = [m.split(":", 1)[-1] for ax, m in dims.items() if REVENUE_BENCH.search(m) or re.search(r"Receivable|CostOfGoods|CostOfRevenue|Purchases|Inventory", m)]
        pct, flag = to_percent(*pv)
        ax, mem = named[0]; local, words = decode(mem); etype = classify(local, words)
        extra = ([bench[0]] if bench and re.search(r'Segment|ProductLine', bench[0]) else []) + [m.split(":", 1)[-1] for a2, m in dims.items() if a2 != ax and m != dims.get(ax) and not GENERIC.search(m.split(":", 1)[-1])]
        rec = dict(kind=kind, axis=ax, member=mem, member_local=local, name_words=words, entity_type=etype, percent=round(pct, 3), scale_flag=flag, benchmark=(bench[0] if bench else None),
                   extra_dims=extra, start=c["start"], end=c["end"], n_dims=len(dims))
        if etype == "named":
            if vt is None: vt = visible_text(txt)
            rec["verify"], rec["evidence"] = corroborate(vt, words, pct)
        rows.append(rec)
    return dict(adsh=adsh, cik=cik, n_contexts=len(ctx), rows=rows)
