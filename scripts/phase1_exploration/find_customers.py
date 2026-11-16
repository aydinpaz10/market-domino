import re, pathlib
names = ["Apple","Microsoft","Meta Platforms","Amazon","Google","Alphabet","TSMC","Taiwan Semiconductor","Samsung","Intel","Micron","NVIDIA","Dell","Cisco","Oracle","OpenAI","SK hynix","Sony","Tesla","Foxconn","Hon Hai","Quanta","Wistron","Flex"]
pat = re.compile("|".join(names))
for p in sorted(pathlib.Path("data/raw").glob("*_10K.txt")):
    t = p.read_text(); print("=====", p.stem); last=-999; n=0
    for m in pat.finditer(t):
        w = t[max(0,m.start()-250): m.end()+250]
        if re.search(r"\d+(\.\d+)?\s?%", w) and re.search(r"more than 10%|10% or more|accounted for|concentration|significant customer|major customer|largest customer", w, re.I) and m.start()-last>1500 and n<4:
            print(" -", w.replace("\n"," ")); last=m.start(); n+=1
