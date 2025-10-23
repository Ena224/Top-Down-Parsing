import re

# Tokenize a production string into symbols: terminals, non-terminals, ε, or operators
def tokenize(s): 
    return re.findall(r"id|[A-Z]'?|ε|[()+*\-/$]|[a-z]+|\+", s.replace(" ", ""))

# Check if a symbol is a non-terminal (uppercase letter, optionally followed by ')
def is_nt(x): 
    return re.fullmatch(r"[A-Z]'?", x) is not None

# Input: number of productions
n = int(input("Please enter the number of productions you want to check: "))

# Dictionary to store productions: LHS → list of RHS alternatives (each as list of tokens)
p = {}
for _ in range(n):
    line = input().strip().replace('→', '->')  # allow → or ->
    if '->' in line:
        l, r = map(str.strip, line.split('->'))  # split LHS and RHS
        # tokenize each RHS alternative and store in dictionary
        p[l] = [tokenize(rhs) for rhs in r.split('|')]

# List of non-terminals
nts = list(p.keys())

# Initialize FIRST and FOLLOW sets as empty sets
FIRST, FOLLOW = {x:set() for x in nts}, {x:set() for x in nts}

# Add end marker $ to FOLLOW of start symbol
if nts: FOLLOW[nts[0]].add('$')

# Function to compute FIRST set of a symbol X
def first(X):
    if not is_nt(X): return {X}        # terminal → FIRST(X) = {X}
    if FIRST[X]: return FIRST[X]        # memoization to avoid recomputation
    r=set()                             # result set for FIRST(X)
    for pro in p[X]:                     # iterate through all productions of X
        if pro==['ε']: r.add('ε'); continue  # X → ε, add ε to FIRST(X)
        for x in pro:                   # iterate symbols in RHS
            if not is_nt(x): r.add(x); break  # terminal → add to FIRST(X) and stop
            fx=first(x); r|=fx-{'ε'}        # add FIRST(x) excluding ε
            if 'ε' not in fx: break         # if x cannot produce ε, stop
        else: r.add('ε')                  # if all symbols produce ε, add ε
    FIRST[X]=r; return r                   # store and return FIRST(X)

# Function to compute FIRST set of a sequence of symbols
def first_seq(seq):
    s=set()
    for x in seq:
        if not is_nt(x): s.add(x); return s   # first terminal → add and stop
        f=first(x); s|=f-{'ε'}                # add FIRST(x) excluding ε
        if 'ε' not in f: return s             # stop if x cannot produce ε
    s.add('ε'); return s                       # if all symbols can produce ε, add ε

# Compute FIRST sets for all non-terminals
for nt in nts: first(nt)

# Compute FOLLOW sets iteratively
chg=True # change flag
while chg:
    chg=False 
    for A,prods in p.items():                  # for each non-terminal and its productions
        for pro in prods:                       # for each production
            for i,B in enumerate(pro):          # loop through symbols with index
                if not is_nt(B): continue      # skip terminals
                beta=pro[i+1:]; f=first_seq(beta)  # β = symbols after B; get FIRST(β)
                before=len(FOLLOW[B])          # store old FOLLOW size
                FOLLOW[B]|=f-{'ε'}             # add FIRST(β) excluding ε
                if 'ε' in f or not beta: FOLLOW[B]|=FOLLOW[A]  # if β can produce ε or empty, add FOLLOW(A)
                if len(FOLLOW[B])>before: chg=True            # if FOLLOW(B) changed, continue loop

# Print FIRST sets
print("\nFIRST sets:")
for x in nts: print(f"FIRST({x}) = {{ {', '.join(sorted(FIRST[x]))} }}")

# Print FOLLOW sets
print("\nFOLLOW sets:")
for x in nts: print(f"FOLLOW({x}) = {{ {', '.join(sorted(FOLLOW[x]))} }}")
