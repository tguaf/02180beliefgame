from belief_revision import (
    belief_base,
    parse_formula,
    entails,
    expand,
    contract,
    revise,
    run_agm_tests,
    print_agm_results,
)


OPERATIONS = {
    "1": "expansion",
    "2": "contraction",
    "3": "revision",
    "q": "quit",
}


def print_belief_base(base):
    print("Current Belief Base:")
    if base:
        for i, formula in enumerate(base):
            print(f"{i}  {formula}")
    else:
        print("  (empty)")


def choose_operation():
    print("\nWhat operation do you want to perform?")
    print("  1 = Expansion")
    print("  2 = Contraction")
    print("  3 = Revision")
    print("  q = Quit")

    while True:
        choice = input("\nYour choice: ").strip().lower()
        if choice in OPERATIONS:
            return OPERATIONS[choice]
        print("Please enter only 1, 2, 3 or q.")


def ask_formula(prompt="What formula are you considering? "):
    while True:
        raw = input(prompt).strip()
        if not raw:
            print("Formula cannot be empty.")
            continue
        try:
            parse_formula(raw)
            return raw
        except Exception as e:
            print(f"Parse error - {e}")
            print("Try again. Syntax: ~p | p & q | p | q | p >> q | p <-> q")


def ask_initial_belief_base():
    print("Enter initial beliefs as comma-separated formulas, or press Enter to start empty.")
    print("Example: p, p >> q, q >> r")
    raw = input("\nInitial beliefs: ").strip()

    if not raw:
        return []

    base = []
    for part in raw.split(","):
        formula = part.strip()
        if not formula:
            continue
        try:
            parse_formula(formula)
            base.append(formula)
        except Exception as e:
            print(f"  Skipping '{formula}' - parse error: {e}")

    return base


def main():
    base = ask_initial_belief_base()

    print_belief_base(base)

    iteration = 0

    while True:
        iteration += 1

        op = choose_operation()

        if op == "quit":
            print("\nFinal Belief Base:")
            print_belief_base(base)
            break

        phi = None

        # EXPANSION
        if op == "expansion":
            print("\nExpansion:")
            phi = ask_formula()
            if phi in base:
                print(f"  '{phi}' is already in the belief base, skipping.")
            else:
                base = expand(base, phi)
                print(f"\nAfter expansion by '{phi}': {base}")

        # CONTRACTION
        elif op == "contraction":
            print("\nContraction:")
            phi = ask_formula()
            before = list(base)
            print(f"  Before - does the base entail '{phi}'? {entails(before, phi)}")
            base = contract(base, phi)
            print(f"  After  - does the base entail '{phi}'? {entails(base, phi)}")
            print(f"\nAfter contraction by '{phi}': {base}")

        # REVISION
        elif op == "revision":
            print("\nRevision:")
            phi = ask_formula()
            if phi in base:
                print(f"  '{phi}' is already in the belief base, skipping.")
            else:
                before = list(base)
                print(f"  Before - does the base entail '{phi}'? {entails(before, phi)}")
                base = revise(base, phi)
                print(f"  After  - does the base entail '{phi}'? {entails(base, phi)}")
                print(f"\nAfter revision by '{phi}': {base}")

        # Show updated belief base
        print_belief_base(base)

        # Run AGM postulate tests
        if phi is not None:
            print(f"\nRunning AGM postulate tests on '{phi}'")
            agm_results = run_agm_tests(base, phi)
            print_agm_results(agm_results)


if __name__ == "__main__":
    main()
