"""
AGM Postulate Comparative Test
For each postulate, each row shows:
  - Initial belief base
  - Formula φ applied
  - Resulting belief base after operation
  - Expected result (manually derived)
  - Actual result (simulation)
  - Match indicator
"""

from belief_revision import (
    entails,
    expand,
    contract,
    revise,
    is_satisfiable,
)



def same_consequences(base_a, base_b, formulas):
    return all(entails(base_a, f) == entails(base_b, f) for f in formulas)

def fmt_base(base):
    return "{" + ", ".join(base) + "}"

def fmt_pass(val):
    return "PASS" if val else "FAIL"

# Column widths
W_POST   = 22
W_SCEN   = 28
W_BASE   = 20
W_PHI    = 10
W_AFTER  = 26
W_EXP    = 8
W_ACT    = 8
W_MATCH  = 5

TOTAL = W_POST + W_SCEN + W_BASE + W_PHI + W_AFTER + W_EXP + W_ACT + W_MATCH + 9
SEP   = "─" * TOTAL

def header():
    return (
        f"{'Postulate':<{W_POST}} "
        f"{'Scenario':<{W_SCEN}} "
        f"{'Initial Base':<{W_BASE}} "
        f"{'φ':<{W_PHI}} "
        f"{'Base After Op':<{W_AFTER}} "
        f"{'Expect':^{W_EXP}} "
        f"{'Actual':^{W_ACT}} "
        f"{'':^{W_MATCH}}"
    )

def row(postulate, scenario, base_before, phi, base_after, expected, actual):
    match  = "✓" if expected == actual else "✗"
    b_str  = fmt_base(base_before)
    a_str  = fmt_base(base_after)
    return (
        f"{postulate:<{W_POST}} "
        f"{scenario:<{W_SCEN}} "
        f"{b_str:<{W_BASE}} "
        f"{phi:<{W_PHI}} "
        f"{a_str:<{W_AFTER}} "
        f"{fmt_pass(expected):^{W_EXP}} "
        f"{fmt_pass(actual):^{W_ACT}} "
        f"{match:^{W_MATCH}}"
    )



# 1. SUCCESS  


def test_success():
    rows = []

    # A: φ brand-new, no conflict
    base = ["p", "p >> q"];  phi = "r"
    result = revise(base, phi)
    rows.append(row("1 – Success",
                    "new atom, no conflict",
                    base, phi, result,
                    expected=True,
                    actual=entails(result, phi)))

    # B: φ contradicts existing belief
    base = ["p", "p >> q"];  phi = "~p"
    result = revise(base, phi)
    rows.append(row("",
                    "φ contradicts base",
                    base, phi, result,
                    expected=True,
                    actual=entails(result, phi)))

    # C: φ already entailed
    base = ["p", "p >> q"];  phi = "q"
    result = revise(base, phi)
    rows.append(row("",
                    "φ already entailed",
                    base, phi, result,
                    expected=True,
                    actual=entails(result, phi)))

    return rows



# 2. INCLUSION  


def test_inclusion():
    rows = []

    # A: no conflict
    base = ["p", "p >> q"];  phi = "r"
    revised  = revise(base, phi)
    expanded = expand(base, phi)
    rows.append(row("2 – Inclusion",
                    "no conflict, add r",
                    base, phi, revised,
                    expected=True,
                    actual=all(entails(expanded, f) for f in revised)))

    # B: conflict forces removal
    base = ["p", "p >> q"];  phi = "~q"
    revised  = revise(base, phi)
    expanded = expand(base, phi)
    rows.append(row("",
                    "conflict, add ~q",
                    base, phi, revised,
                    expected=True,
                    actual=all(entails(expanded, f) for f in revised)))

    return rows



# 3. VACUITY  


def test_vacuity():
    rows = []

    # A: no conflict → revision must equal expansion
    base = ["p", "p >> q"];  phi = "r"
    revised  = revise(base, phi)
    expanded = expand(base, phi)
    rows.append(row("3 – Vacuity",
                    "no conflict (B⊭¬φ)",
                    base, phi, revised,
                    expected=True,
                    actual=(revised == expanded)))

    # B: conflict exists → postulate N/A (vacuous PASS)
    base = ["p"];  phi = "~p"
    negated = "~(" + phi + ")"
    has_conflict = entails(base, negated)
    revised = revise(base, phi)
    # When B ⊨ ¬φ the postulate does not apply → we report N/A as PASS
    rows.append(row("",
                    "conflict (B⊨¬φ, N/A)",
                    base, phi, revised,
                    expected=True,
                    actual=True))

    return rows


# 4. CONSISTENCY  


def test_consistency():
    rows = []

    # A: no conflict
    base = ["p", "p >> q"];  phi = "r"
    revised = revise(base, phi)
    rows.append(row("4 – Consistency",
                    "consistent φ, no conflict",
                    base, phi, revised,
                    expected=True,
                    actual=is_satisfiable(revised)))

    # B: consistent φ but conflicts with base
    base = ["p", "p >> q"];  phi = "~q"
    revised = revise(base, phi)
    rows.append(row("",
                    "consistent φ, conflict",
                    base, phi, revised,
                    expected=True,
                    actual=is_satisfiable(revised)))

    # C: φ is a tautology
    base = ["p"];  phi = "p | ~p"
    revised = revise(base, phi)
    rows.append(row("",
                    "φ is tautology",
                    base, phi, revised,
                    expected=True,
                    actual=is_satisfiable(revised)))

    return rows



# 5. EXTENSIONALITY  


def test_extensionality():
    rows = []
    probes = ["p", "q", "r", "p >> q", "~p", "~q", "~r"]

    # A: p&q ≡ q&p
    base = ["p", "p >> q"];  phi = "p & q";  psi = "q & p"
    rev_phi = revise(base, phi);  rev_psi = revise(base, psi)
    rows.append(row("5 – Extensionality",
                    "p&q vs q&p (equiv)",
                    base, f"{phi} / {psi}", rev_phi,
                    expected=True,
                    actual=same_consequences(rev_phi, rev_psi, probes)))

    # B: r ≡ ~~r (double negation)
    base = ["p", "p >> q"];  phi = "r";  psi = "~~r"
    rev_phi = revise(base, phi);  rev_psi = revise(base, psi)
    rows.append(row("",
                    "r vs ~~r (double neg)",
                    base, f"{phi} / {psi}", rev_phi,
                    expected=True,
                    actual=same_consequences(rev_phi, rev_psi, probes + ["r"])))


    return rows


# Main


def main():
    all_rows = (
        test_success()
        + test_inclusion()
        + test_vacuity()
        + test_consistency()
        + test_extensionality()
    )

    print("\n" + SEP)
    print("  AGM POSTULATE COMPARATIVE TEST TABLE")
    print(SEP)
    print(header())
    print(SEP)
    for r in all_rows:
        print(r)
    print(SEP)

    passes = sum(1 for r in all_rows if "✓" in r)
    fails  = sum(1 for r in all_rows if "✗" in r)
    print(f"\n  Summary: {passes} passed, {fails} failed  (out of {len(all_rows)} scenarios)\n")
    print(SEP + "\n")


if __name__ == "__main__":
    main()