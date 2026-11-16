"""Prose customer extractor: finds 'NAME accounted for X% of revenue' style statements in the visible 10-K text.
Complements the XBRL extractor for filers that name a customer only in prose. Conservative by design:
one name and one percentage per statement (or an equal-length 'respectively' list); anonymous labels are dropped."""
import re, html, gzip, sys
sys.path.insert(0, "exposure_pilot/scripts")
from xbrl_extract import visible_text, classify

CUE = re.compile(r"\b(accounted for|accounting for|accounts for|represented|represents|representing|comprised|constituted|made up|was responsible for|contributed|generated)\b", re.I)
AFTER = re.compile(r"^[\s,\w\-’'\"“”()]{0,60}?(?:approximately|about|roughly|over|more than|nearly|around)?\s*(\d{1,3}(?:\.\d+)?)\s?(?:%|percent)(?P<rest>.{0,200})", re.S | re.I)
BASIS = re.compile(r"of\s+(?:(?:our|the Company[’']?s?|its|total|net|consolidated|gross|annual|company)\s+)*(?:revenues?|net sales|sales|net revenues?)\b", re.I)
NONREV = re.compile(r"(receivable|purchases|cost of|inventory|backlog|accounts payable|expenses?)", re.I)
CAP = r"[A-Z][\w&'’.\-]*"
CHAIN = re.compile(rf"((?:{CAP}(?:\s+(?:and|&|of|de|the|del)\s+|\s+|,\s+(?:and\s+)?))*{CAP})\s*(?:\([^)]{{0,70}}\)\s*)?(?:,\s*[^,;.]{{1,90}},)?\s*(?:,\s*)?(?:which|who|that)?\s*(?:,\s*)?$")
LEAD = set("the sales revenue revenues our net total customer customers fiscal year company in during for and with from to by of as a an each both two three one largest top major also additionally however accordingly specifically notably january february march april may june july august september october november december q1 q2 q3 q4 first second third fourth quarter".split())
BAD_NAME = re.compile(r"^(we|our|us|the company|company|it|its|this|that|these|those|revenue|revenues|sales|net|total|none|no|all|each|which|customer|customers|other|others|united states|u\.?s\.?|international|domestic)$", re.I)
REJECT_CTX = re.compile(r"\b(no (?:other )?customers?|none of our customers|any (?:single )?customer|a customer|one customer|customers? that|customers? who|each of)\b", re.I)
GOVT = re.compile(r"(government|department|agency|army|navy|air force|medicare|medicaid|federal|\bDoW\b|\bDoD\b|\bDHS\b)", re.I)

def clean_chain(s):
    toks = s.split()
    while toks and toks[0].lower().strip(",.") in LEAD: toks = toks[1:]
    while toks and toks[-1].lower().strip(",.") in ("and", "&", "of", "the"): toks = toks[:-1]
    return " ".join(toks).strip(" ,")

def split_names(chain):
    """Return list of candidate names; chain like 'Amazon.com Inc. and Fred Meyer Inc.' -> two names unless the whole chain is a single company."""
    chain = re.sub(r",\s*(Inc|Corp|Corporation|LLC|Ltd|Co|Company|L\.P|LP|PLC)\b\.?", r" \1", chain)
    chain = clean_chain(chain)
    if not chain: return []
    parts = re.split(r"\s+and\s+|\s*,\s+(?=[A-Z])|\s+&\s+(?=[A-Z][a-z]+\s+(?:Inc|Corp|LLC|Ltd))", chain)
    return [clean_chain(p) for p in parts if clean_chain(p)]

def extract_prose(text, window=260):
    out = []; seen = set()
    for m in CUE.finditer(text):
        a = AFTER.match(text[m.end(): m.end() + 300])
        if not a: continue
        rest = a.group("rest"); pcts = [float(a.group(1))]
        # additional percentages in a 'X% and Y%' / 'X%, Y% and Z%' list directly following
        tail = text[m.end() + a.start(1): m.end() + a.start(1) + 120]
        lst = re.match(r"\d{1,3}(?:\.\d+)?\s?%(?:\s*(?:,|and)\s*(?:and\s*)?\d{1,3}(?:\.\d+)?\s?%)*", tail)
        if lst: pcts = [float(x) for x in re.findall(r"(\d{1,3}(?:\.\d+)?)\s?%", lst.group(0))]
        after_pct = text[m.end() + a.start(1): m.end() + a.start(1) + 260]
        if not BASIS.search(after_pct[:200]): continue
        basis_m = BASIS.search(after_pct[:200]); pre_basis = after_pct[:basis_m.start()]
        if NONREV.search(after_pct[: basis_m.end() + 40]) and not re.search(r"revenue|sales", after_pct[:basis_m.end()], re.I): continue
        before = text[max(0, m.start() - 110): m.start()]
        seg = re.split(r"(?<=[a-z0-9\)])\.\s+(?=[A-Z])|;\s+|:\s+", before)[-1]
        c = CHAIN.search(seg.rstrip())
        if not c: continue
        pre = seg[: c.start(1)]
        if re.search(r"[A-Z][\w’']*\)?\s*(?:,|\band)\s*$", pre): continue   # chain is the tail of a name list (aggregate)
        names = split_names(c.group(1))
        if not names: continue
        ctx = text[max(0, m.start() - 160): m.end() + 260]
        ss = max([text.rfind(". ", 0, m.start()), text.rfind("; ", 0, m.start())] + [m.start() - 300]) + 1
        se = text.find(". ", m.end() + 40); se = m.end() + 260 if se < 0 or se > m.end() + 400 else se
        sent = text[ss: se]
        sy = [int(y) for y in re.findall(r"\b(20[12]\d)\b", sent)]
        sdates = [int(y) for y in re.findall(r"ended\s+[A-Za-z]+\s+\d{1,2},?\s+(20\d\d)", sent)]
        yb = list(re.finditer(r"\b(?:in|during|for|fiscal|year)\s+(?:fiscal\s+|year\s+)?(20[12]\d)\s*,?\s*$", text[ss: m.start() - len(c.group(1)) if False else m.start()]))
        ref_year = int(yb[-1].group(1)) if yb and len(text[ss: m.start()]) - yb[-1].end() < 60 and not re.search(r"20[12]\d[^.]{0,12}(?:and|,)\s*20[12]\d", text[ss: m.start()][yb[-1].start() - 14: yb[-1].end()]) else None
        if not sy:
            prev = text[max(0, ss - 220): ss]; sdates = [int(y) for y in re.findall(r"ended\s+[A-Za-z]+\s+\d{1,2},?\s+(20\d\d)", prev)]; sy = sdates[:]
        if re.search(r"\b(segment|division|product line|business unit)\b|sales of (?:these|certain|its|our|such)\s+(?:\w+\s+)?products", sent[len(sent) // 4:], re.I) and not re.search(r"consolidated", sent, re.I): continue
        if re.search(r"(?:more than|over|greater than|exceed\w*|at least|in excess of)\s*$", text[max(0, m.end() + a.start(1) - 25): m.end() + a.start(1)], re.I): continue
        if REJECT_CTX.search(seg) and len(names) == 0: continue
        resp = bool(re.search(r"respectively", after_pct[:260], re.I)); each = bool(re.search(r"\b(each|combined|collectively|together|in the aggregate|aggregate)\b", seg + " " + after_pct[:120], re.I))
        multi_year = len(pcts) > 1 and not resp
        yrs = [int(y) for y in re.findall(r"\b(20[12]\d)\b", after_pct[: 260])]
        ymatch = len(pcts) > 1 and len(names) == 1 and len(yrs) >= len(pcts) and (yrs[: len(pcts)] == sorted(yrs[: len(pcts)], reverse=True) or yrs[: len(pcts)] == sorted(yrs[: len(pcts)]))
        if (len(names) > 1 and re.search(r"\b(aggregate|combined|collectively|together)\b", text[max(0, m.start() - 160): m.end() + 200], re.I)) or re.search(r"\b(top|largest|biggest)\s+(?:(?:two|three|four|five|ten|\d+)\s+)", seg, re.I): continue
        if re.search(r"internal control over financial reporting|of (?:our )?total assets|excluded from|acquisition of|end[- ]markets?|joint venture|categor(?:y|ies)", ctx, re.I): continue
        if resp and len(names) < len(pcts): continue
        if len(names) == len(pcts) and (resp or len(names) == 1): pairs = list(zip(names, pcts)); mode = "single" if len(names) == 1 and not multi_year else "respectively"
        elif ymatch:
            ys = yrs[: len(pcts)]; cur = pcts[ys.index(max(ys))]; pairs = [(names[0], cur)]; mode = "multi_year_matched"
        elif len(names) == 1 and len(pcts) > 1: pairs = [(names[0], pcts[0])]; mode = "multi_pct_first"
        elif len(names) > 1 and len(pcts) == 1 and each: pairs = [(n, pcts[0]) for n in names]; mode = "each_same_pct"
        else: continue
        for n, p in pairs:
            if BAD_NAME.match(n) or len(n) < 3 or len(n) > 60: continue
            if classify(re.sub(r"[^A-Za-z0-9]", "", n), n) == "anonymous": continue
            key = (n.lower(), p)
            if key in seen: continue
            seen.add(key)
            out.append(dict(name=n, percent=p, mode=mode, govt=bool(GOVT.search(n)), evidence=re.sub(r"\s+", " ", ctx), years=sy, dates=sdates, ref_year=ref_year))
    # reverse form: 'X% of our revenue was from NAME'
    for m in re.finditer(r"(\d{1,3}(?:\.\d+)?)\s?(?:%|percent)\s+of\s+(?:(?:our|total|net|the Company[’']?s?)\s+)*(?:revenues?|net sales|sales)\b[^.;]{0,80}?\b(?:was|were|came|derived|generated|attributable)\b[^.;]{0,30}?\b(?:from|to|by)\s+(" + CAP + r"(?:\s+" + CAP + r"){0,3})", text):
        n = clean_chain(m.group(2)); p = float(m.group(1)); key = (n.lower(), p)
        if key in seen or BAD_NAME.match(n) or len(n) < 3 or classify(re.sub(r"[^A-Za-z0-9]", "", n), n) == "anonymous": continue
        seen.add(key); out.append(dict(name=n, percent=p, mode="reverse", govt=bool(GOVT.search(n)), evidence=re.sub(r"\s+", " ", text[max(0, m.start() - 120): m.end() + 120])))
    # table form: a row 'NAME 21.7 % 21.8 %' close to a major-customer lead-in
    for m in re.finditer(r"(?:customers?|revenues? from|sales to)[^.]{0,220}?(?:10\s?%|ten percent|more than|exceed)", text, re.I):
        w = text[m.start(): m.end() + 900]
        for r in re.finditer(r"(" + CAP + r"(?:\s+" + CAP + r"){0,3})\s+(\d{1,2}(?:\.\d+)?)\s?%(?:\s+\d{1,2}(?:\.\d+)?\s?%)*", w):
            n = clean_chain(r.group(1)); p = float(r.group(2)); key = (n.lower(), p)
            if key in seen or BAD_NAME.match(n) or len(n) < 3 or classify(re.sub(r"[^A-Za-z0-9]", "", n), n) == "anonymous": continue
            seen.add(key); out.append(dict(name=n, percent=p, mode="table", govt=bool(GOVT.search(n)), evidence=re.sub(r"\s+", " ", w[:400])))
    # appositive form: 'X% of our revenue from our top customer, NAME'
    for m in re.finditer(r"(\d{1,3}(?:\.\d+)?)\s?(?:%|percent)\s+of\s+(?:(?:our|total|net|the Company[’']?s?)\s+)*(?:revenues?|net sales|sales)\s+from\s+(?:our|its|the)\s+(?:[\w\-]+\s+){0,3}?customers?,?\s+(" + CAP + r"(?:\s+" + CAP + r"){0,3})", text):
        n = clean_chain(m.group(2)); p = float(m.group(1)); key = (n.lower(), p)
        if key in seen or BAD_NAME.match(n) or len(n) < 3 or classify(re.sub(r"[^A-Za-z0-9]", "", n), n) == "anonymous": continue
        seen.add(key); out.append(dict(name=n, percent=p, mode="appositive", govt=bool(GOVT.search(n)), evidence=re.sub(r"\s+", " ", text[max(0, m.start() - 120): m.end() + 120])))
    return out

def load_text(path):
    return visible_text(gzip.decompress(open(path, "rb").read()).decode("utf-8", "replace"))
