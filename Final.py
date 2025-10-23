import re

def tokenize(s): return re.findall(r"id|[A-Z]'?|ε|[()+*\-/$]|[a-z]+|\+", s.replace(" ", ""))
def is_nt(x): return re.fullmatch(r"[A-Z]'?", x) is not None

n = int(input("Please enter the number of productions you want to check: "))
p = {}
for _ in range(n):
    line = input().strip().replace('→', '->')  # supports → or ->
    if '->' in line:
        l, r = map(str.strip, line.split('->'))
        p[l] = [tokenize(rhs) for rhs in r.split('|')]

nts = list(p.keys())
FIRST, FOLLOW = {x:set() for x in nts}, {x:set() for x in nts}
if nts: FOLLOW[nts[0]].add('$')

def first(X):
    if not is_nt(X): return {X}
    if FIRST[X]: return FIRST[X] #avoid recomputation
    r=set()
    for pro in p[X]:
        if pro==['ε']: r.add('ε'); continue
        for x in pro: #rhs 
            if not is_nt(x): r.add(x); break
            fx=first(x); r|=fx-{'ε'}
            if 'ε' not in fx: break
        else: r.add('ε')
    FIRST[X]=r; return r

def first_seq(seq):
    s=set()
    for x in seq:
        if not is_nt(x): s.add(x); return s
        f=first(x); s|=f-{'ε'}
        if 'ε' not in f: return s
    s.add('ε'); return s

for nt in nts: first(nt)

chg=True #change flag 
while chg:
    chg=False 
    for A,prods in p.items():
        for pro in prods:
            for i,B in enumerate(pro):
                if not is_nt(B): continue
                beta=pro[i+1:]; f=first_seq(beta)
                before=len(FOLLOW[B])
                FOLLOW[B]|=f-{'ε'}
                if 'ε' in f or not beta: FOLLOW[B]|=FOLLOW[A]
                if len(FOLLOW[B])>before: chg=True

print("\nFIRST sets:")
for x in nts: print(f"FIRST({x}) = {{ {', '.join(sorted(FIRST[x]))} }}")
print("\nFOLLOW sets:")
for x in nts: print(f"FOLLOW({x}) = {{ {', '.join(sorted(FOLLOW[x]))} }}")
