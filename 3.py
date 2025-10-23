import re

def tokenize(s):
    # order matters: match id before [a-z]+
    return re.findall(r"id|[A-Z]'?|ε|[()+*\-/$]|[a-z]+|\+", s.replace(" ", ""))

def is_nt(x): 
    return re.fullmatch(r"[A-Z]'?", x) is not None

n = int(input("No. of productions: "))
p = {}

for _ in range(n):
    line = input().strip()
    if '->' not in line:
        continue
    l, r = map(str.strip, line.split('->'))
    p[l] = [tokenize(rhs) for rhs in r.split('|')]

nts = list(p.keys())
FIRST, FOLLOW = {x: set() for x in nts}, {x: set() for x in nts}
FOLLOW[nts[0]].add('$')

def first(X):
    if not is_nt(X):
        return {X}
    if FIRST[X]:
        return FIRST[X]
    res = set()
    for pro in p[X]:
        if pro == ['ε']:
            res.add('ε')
            continue
        for x in pro:
            if not is_nt(x):
                res.add(x)
                break
            fx = first(x)
            res |= fx - {'ε'}
            if 'ε' not in fx:
                break
        else:
            res.add('ε')
    FIRST[X] = res
    return res

def first_seq(seq):
    s = set()
    for x in seq:
        if not is_nt(x):
            s.add(x)
            return s
        f = first(x)
        s |= f - {'ε'}
        if 'ε' not in f:
            return s
    s.add('ε')
    return s

# compute FIRST sets
for nt in nts:
    first(nt)

# compute FOLLOW sets
changed = True
while changed:
    changed = False
    for A, prods in p.items():
        for pro in prods:
            for i, B in enumerate(pro):
                if not is_nt(B): 
                    continue
                beta = pro[i+1:]
                f_beta = first_seq(beta)
                before = len(FOLLOW[B])
                FOLLOW[B] |= f_beta - {'ε'}
                if 'ε' in f_beta or not beta:
                    FOLLOW[B] |= FOLLOW[A]
                if len(FOLLOW[B]) > before:
                    changed = True

print("\nFIRST sets:")
for x in nts: 
    print(f"FIRST({x}) = {{ {', '.join(sorted(FIRST[x]))} }}")

print("\nFOLLOW sets:")
for x in nts: 
    print(f"FOLLOW({x}) = {{ {', '.join(sorted(FOLLOW[x]))} }}")
