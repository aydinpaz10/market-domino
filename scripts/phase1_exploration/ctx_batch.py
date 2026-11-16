import re, pathlib
Q = [("CRWV","Microsoft"),("CRUS","Apple"),("AVGO","Apple"),("ANET","Microsoft"),("AMAT","TSMC|Taiwan Semiconductor"),
     ("LRCX","Samsung|TSMC|Taiwan Semiconductor"),("MU","NVIDIA"),("SMCI","NVIDIA"),("AMD","Microsoft|Meta Platforms"),
     ("NVDA","Taiwan Semiconductor|TSMC"),("COHR","Apple|NVIDIA"),("MRVL","Amazon"),("LITE","Apple|NVIDIA|Alphabet|Google"),("TER","Samsung|Apple")]
for tk, pat in Q:
    t = pathlib.Path(f"data/raw/{tk}_10K.txt").read_text(); last=-9999; n=0
    print(f"##### {tk} / {pat}  mentions={len(re.findall(pat,t))}")
    for m in re.finditer(pat, t):
        if m.start()-last>2500 and n<2:
            print("   ...", t[max(0,m.start()-200):m.end()+260]); last=m.start(); n+=1
