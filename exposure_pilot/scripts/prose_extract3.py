"""Prose extractor v3.
1) dollar-then-percent: 'NAME was our largest customer, representing $349.9 million or 22.5% of total revenues'
2) documented relationships WITHOUT a percentage: 'our largest customers are A, B and C', 'customers include A and B', 'NAME, our largest customer'
Documented rows never carry a percentage and are never used for revenue-at-risk."""
import re, sys
sys.path.insert(0, "exposure_pilot/scripts")
from prose_extract import extract_prose, clean_chain, split_names, CAP, BAD_NAME, GOVT
from xbrl_extract import classify

# ---- 1. dollar then percent ------------------------------------------------------------
DOLLAR = re.compile(r"\$\s?[\d.,]+\s?(?:million|billion|thousand)?\s?(?:,|\()?\s*(?:or|representing|which (?:was|represented|represents))\s+(?:approximately |about )?(\d{1,3}(?:\.\d+)?)\s?(?:%|percent)\s+of\s+(?:(?:our|the Company[’']?s?|its|total|net|consolidated)\s+)*(?:revenues?|net sales|sales|net revenues?)", re.I)
NAMECH = re.compile(rf"((?:{CAP}(?:\s+(?:and|&|of|de|the)\s+|\s+|,\s+(?:and\s+)?))*{CAP})\s*(?:\([^)]{{0,70}}\)\s*)?(?:,\s*)?(?:was|is|were|represented|accounted for|being)?[^.$%]{{0,70}}$")
def extract_dollar(text):
    out = []
    for m in DOLLAR.finditer(text):
        before = text[max(0, m.start() - 230): m.start()]
        seg = re.split(r"(?<=[a-z0-9\)])\.\s+(?=[A-Z])|;\s+", before)[-1]
        if not re.search(r"customer|sales to|revenue from|purchaser|distributor|retailer|licensee|partner", seg, re.I): continue
        c = NAMECH.search(seg)
        if not c: continue
        names = split_names(c.group(1))
        if len(names) != 1: continue
        n = names[0]
        if BAD_NAME.match(n) or len(n) < 3 or classify(re.sub(r"[^A-Za-z0-9]", "", n), n) == "anonymous": continue
        ctx = re.sub(r"\s+", " ", text[max(0, m.start() - 200): m.end() + 120])
        yrs = [int(y) for y in re.findall(r"\b(20[12]\d)\b", seg + " " + m.group(0))]
        out.append(dict(name=n, percent=float(m.group(1)), mode="dollar_then_percent", govt=bool(GOVT.search(n)), evidence=ctx, years=yrs, dates=[int(y) for y in re.findall(r"ended\s+[A-Za-z]+\s+\d{1,2},?\s+(20\d\d)", seg)], ref_year=None))
    return out

# ---- 2. documented relationships (no percentage) ----------------------------------------
LISTCUE = re.compile(r"(?:our|its|the Company[’']?s?|their)\s+(?:(?:largest|major|principal|significant|key|primary|top|largest\s+\w+|most\s+significant|important|material|\w+)\s+){0,2}customers?\s+(?:are|include|including|have included|has included|such as|were|consist of|comprise)[:\s]+|customers?\s+(?:include|including|such as|like)\s+", re.I)
SENT_END = re.compile(r"(?<=[a-z0-9\)])\.\s+(?=[A-Z])")
NEG = re.compile(r"\b(competitors?|compete|competing|suppliers?|vendors?|manufacturers? of our|sourced|purchase[sd]? from|licensors?|lenders?|investors?|auditors?|landlords?)\b", re.I)
BIO = re.compile(r"\b(she|he|her|his|worked|experience|Ms\.|Mr\.|Dr\.|career|joined|served|prior to)\b")
PROSPECT = re.compile(r"\b(prospective|potential|future|target customers?|intend|expect to|may become|could become|pipeline|pursuing|announced projects?)\b", re.I)
PLATFORM = re.compile(r"(?<!Meta )\b(platforms?|marketplaces?|e-commerce channels?|credit cards?|debit cards?|Drive\b|file storage|collect and store|app stores?)\b", re.I)
POSSESSIVE = re.compile(r"(?<!Company)(?<!our)\b([A-Z][A-Za-z0-9]+)[’']s\s+(?:\w+\s+){0,2}customers?")
GENERIC_ONE = set("diagnostics systems solutions services products technologies industries partners holdings global american national general united first capital energy health medical digital advanced others other".split())
APPOS = re.compile(rf"({CAP}(?:\s+{CAP}){{0,3}}),?\s+(?:which is |who is |that is )?(?:our|its|the Company[’']?s?)\s+(?:(?:largest|major|principal|significant|key|primary|top|single largest|second largest|third largest)\s+)+customers?\b", re.I)
SUFFIX_OK = {"inc.", "corp.", "co.", "ltd.", "cos.", "llc.", "l.p.", "n.v."}
def _cut(n):
    """cut a name at the first token that ends a sentence ('Apple. Walmart' -> 'Apple'); keep legal suffixes like 'Inc.'"""
    out = []
    for t in n.split():
        if t.endswith(".") and t.lower() not in SUFFIX_OK: out.append(t.rstrip(".")); break
        out.append(t)
    return " ".join(out).strip(" ,;")
def extract_documented(text):
    out = []; seen = set()
    for m in LISTCUE.finditer(text):
        ss = max(text.rfind(". ", 0, m.start()), text.rfind("; ", 0, m.start())) + 1
        tail = text[m.end(): m.end() + 260]; se = SENT_END.search(tail); sentence_tail = tail[: se.start()] if se else tail[:200]
        head = text[ss: m.end()]
        if BIO.search(head) or PROSPECT.search(head + sentence_tail[:120]) or PLATFORM.search(head + sentence_tail[:120]): continue
        pm = POSSESSIVE.search(head)
        if pm: continue
        if NEG.search(head) and not re.search(r"customers?\s+(?:are|include)", head, re.I): continue
        if NEG.search(sentence_tail[:90]): continue
        tail_clean = re.sub(r"\([^)]{0,50}\)", " ", sentence_tail)
        chain = re.findall(rf"{CAP}(?:\s+{CAP}){{0,3}}", tail_clean)
        names = [_cut(clean_chain(c)) for c in chain]
        for n in names[:8]:
            if not n or len(n) < 3 or BAD_NAME.match(n) or GOVT.search(n) or n.lower() in GENERIC_ONE: continue
            if classify(re.sub(r"[^A-Za-z0-9]", "", n), n) == "anonymous": continue
            key = n.lower()
            if key in seen: continue
            seen.add(key); out.append(dict(name=n, cue="customer_list", evidence=re.sub(r"\s+", " ", (head[-170:] + sentence_tail[:230]))))
    for m in APPOS.finditer(text):
        n = _cut(clean_chain(m.group(1)))
        if " " in m.group(1) and re.search(r"[a-z]\.\s+[A-Z]", m.group(1)): continue
        if not n or len(n) < 3 or BAD_NAME.match(n) or n.lower() in seen: continue
        seen.add(n.lower()); out.append(dict(name=n, cue="named_largest_customer", evidence=re.sub(r"\s+", " ", text[max(0, m.start() - 120): m.end() + 200])))
    return out
