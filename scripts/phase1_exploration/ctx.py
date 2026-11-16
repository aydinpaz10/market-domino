import re, pathlib, sys
tk, name, k = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv)>3 else 3
t = pathlib.Path(f"data/raw/{tk}_10K.txt").read_text(); last=-9999; n=0
for m in re.finditer(name, t):
    if m.start()-last>1200 and n<k:
        print(f"[{tk}/{name}] ...", t[max(0,m.start()-220):m.end()+260]); print(); last=m.start(); n+=1
print(f"[{tk}/{name}] total mentions:", len(re.findall(name,t)))
