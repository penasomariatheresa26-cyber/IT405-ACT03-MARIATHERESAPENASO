import importlib
import itertools
import sys

# Step 1: Load your parameters without retyping them or changing IT405_A03_2310115-2.py
P = importlib.import_module("IT405_A03_2310115-2")
FACTS = [("parent", older, younger) for older, younger in P.FACTS]
STEP8 = ("parent",) + tuple(P.STEP8)  # ('parent', 'luis', 'luis')

# Step 4 & Step 7: Rules as (head, [conditions])
RULES = [
    (("grandparent", "X", "Z"), [("parent", "X", "Y"), ("parent", "Y", "Z")]),
    (("ancestor", "X", "Z"), [("parent", "X", "Z")]),
    (("ancestor", "X", "Z"), [("parent", "X", "Y"), ("ancestor", "Y", "Z")]),
]

DEPTH_LIMIT = 60


def is_var(t):
    # Any string starting with an uppercase letter is a logic variable
    return isinstance(t, str) and t[:1].isupper()


def walk(t, b):
    while is_var(t) and t in b:
        t = b[t]
    return t


def unify(x, y, bindings):
    if len(x) != len(y):
        return None
    b = dict(bindings)
    for s, t in zip(x, y):
        s, t = walk(s, b), walk(t, b)
        if s == t:
            continue
        if is_var(s):
            b[s] = t
        elif is_var(t):
            b[t] = s
        else:
            return None
    return b


# Step 2: Return dictionary of bindings on match, or None on mismatch
# Note: {} means matched with no variable bindings needed (truthiness check would fail on {})
def matches(pattern, fact):
    return unify(pattern, fact, {})


_fresh = itertools.count(1)


def _rename(rule):
    # Rename rule variables each time a rule is applied so they don't collide across recursions
    n = next(_fresh)
    r = lambda term: tuple(f"{t}_{n}" if is_var(t) else t for t in term)
    head, body = rule
    return r(head), [r(g) for g in body]


def _solve(goals, b, depth, facts):
    if not goals:
        yield b
        return
    if depth > DEPTH_LIMIT:
        raise RuntimeError(
            f"depth bound of {DEPTH_LIMIT} rule steps reached — "
            "the search keeps going deeper without the goal getting smaller"
        )

    first, rest = goals[0], goals[1:]

    # Step 5: Try facts first
    for fact in facts:
        nb = unify(first, fact, b)
        if nb is not None:
            yield from _solve(rest, nb, depth, facts)

    # Then try rules
    for rule in RULES:
        head, body = _rename(rule)
        nb = unify(first, head, b)
        if nb is not None:
            yield from _solve(body + rest, nb, depth + 1, facts)


def query(goal, facts=None):
    answers = []
    target_facts = FACTS if facts is None else facts
    for b in _solve([goal], {}, 0, target_facts):
        ans = {v: walk(v, b) for v in goal if is_var(v)}
        if ans not in answers:
            answers.append(ans)
    return answers


def pairs(answers, a="X", b="Z"):
    return sorted((x[a], x[b]) for x in answers)


if __name__ == "__main__":
    print("FACTS:")
    for f in FACTS:
        print(f"{f[0]}({f[1]}, {f[2]}).")

    print("\nRULES:")
    print("  grandparent(X, Z) :- parent(X, Y), parent(Y, Z).")
    print("  ancestor(X, Z)    :- parent(X, Z).")
    print("  ancestor(X, Z)    :- parent(X, Y), ancestor(Y, Z).")

    # Step 3: Test matches against ("parent", "X", "ben") and a valid fact
    print("\nSTEP 3 matches(('parent', 'X', 'ben'), fact) on every fact:")
    found_ben = [m for m in (matches(("parent", "X", "ben"), f) for f in FACTS) if m is not None]
    print(" ", found_ben if found_ben else "no match: ben is not in my facts (None every time)")

    child = FACTS[4][2]  # 'jom'
    found_child = [m for m in (matches(("parent", "X", child), f) for f in FACTS) if m is not None]
    print(f"  with ('parent', 'X', '{child}'):", found_child)
    print("  empty binding match:", matches(FACTS[0], FACTS[0]), "-> {} is a match, not a failure")

    # Step 6: Grandparents (5 pairs)
    gp = pairs(query(("grandparent", "X", "Z")))
    print(f"\nSTEP 6 -- grandparents ({len(gp)}):")
    for x, z in gp:
        print(f"  grandparent({x}, {z})")

    # Step 7: Ancestors (17 pairs)
    anc = pairs(query(("ancestor", "X", "Z")))
    print(f"\nSTEP 7 -- ancestors ({len(anc)}):")
    for x, z in anc:
        print(f"  ancestor({x}, {z})")

    # Step 8: Add STEP8 ('parent', 'luis', 'luis') for this query only
    print(f"\nSTEP 8 add {STEP8[0]}({STEP8[1]}, {STEP8[2]}) and ask for all ancestors again:")
    try:
        query(("ancestor", "X", "Z"), FACTS + [STEP8])
    except RuntimeError as e:
        print("  RuntimeError:", e)

    old_limit = sys.getrecursionlimit()
    try:
        globals()["DEPTH_LIMIT"] = 10**9
        query(("ancestor", "X", "Z"), FACTS + [STEP8])
    except RecursionError as e:
        print("  without the depth bound -> RecursionError:", e)
    finally:
        globals()["DEPTH_LIMIT"] = 60
        sys.setrecursionlimit(old_limit)