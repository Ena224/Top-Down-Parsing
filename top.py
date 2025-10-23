from collections import defaultdict

# --- Step 1: Input grammar ---
grammar = defaultdict(list)
n = int(input("Enter number of productions: "))

print("Enter grammar in format NonTerminal->production1|production2|... (use ε for empty):")
for _ in range(n):
    line = input().strip()
    nt, prods = line.split("->")
    for prod in prods.split('|'):
        symbols = []
        i = 0
        while i < len(prod):
            # Handle multi-character nonterminals like S'
            if i + 1 < len(prod) and prod[i].isupper() and prod[i+1] == "'":
                symbols.append(prod[i:i+2])
                i += 2
            else:
                symbols.append(prod[i])
                i += 1
        grammar[nt].append(symbols)

non_terminals = list(grammar.keys())
terminals = set()

# --- Identify terminals ---
for prods in grammar.values():
    for prod in prods:
        for symbol in prod:
            if symbol not in grammar and symbol != 'ε':
                terminals.add(symbol)

# --- Step 2: Compute FIRST sets ---
FIRST = defaultdict(set)

def first(X):
    if X in terminals:
        return {X}
    if FIRST[X]:
        return FIRST[X]
    result = set()
    for prod in grammar[X]:
        if prod[0] == 'ε':
            result.add('ε')
        else:
            for symbol in prod:
                temp = first(symbol)
                result.update(temp - {'ε'})
                if 'ε' not in temp:
                    break
            else:
                result.add('ε')
    FIRST[X] = result
    return result

def first_of_string(symbols):
    result = set()
    for sym in symbols:
        result.update(FIRST[sym] - {'ε'})
        if 'ε' not in FIRST[sym]:
            break
    else:
        result.add('ε')
    return result

for nt in non_terminals:
    first(nt)

# --- Step 3: Compute FOLLOW sets ---
FOLLOW = defaultdict(set)
start_symbol = non_terminals[0]
FOLLOW[start_symbol].add('$')

changed = True
while changed:
    changed = False
    for A in non_terminals:
        for prod in grammar[A]:
            for i, B in enumerate(prod):
                if B in non_terminals:
                    follow_before = FOLLOW[B].copy()
                    beta = prod[i+1:]
                    if beta:
                        f = first_of_string(beta)
                        FOLLOW[B].update(f - {'ε'})
                        if 'ε' in f:
                            FOLLOW[B].update(FOLLOW[A])
                    else:
                        FOLLOW[B].update(FOLLOW[A])
                    if FOLLOW[B] != follow_before:
                        changed = True

# --- Step 4: Output FIRST and FOLLOW ---
print("\nFIRST sets:")
for nt in non_terminals:
    print(f"{nt}: {sorted(FIRST[nt])}")

print("\nFOLLOW sets (corrected):")
for nt in non_terminals:
    print(f"{nt}: {sorted(FOLLOW[nt])}")
