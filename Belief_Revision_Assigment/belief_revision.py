from itertools import combinations as _combinations

# Initial Belief Base - change here to modify the initial beliefs
belief_base = []


# Manual CNF + Resolution-based Logical Entailment

# Input syntax:
# ~p          means NOT p
# p & q       means p AND q
# p | q       means p OR q
# p >> q      means p IMPLIES q
# p <-> q     means p IFF q
# Parentheses are allowed: (p >> q) & p


# Formula representation 
# We represent formulas as tuples:
# ('VAR', 'p')
# ('NOT', formula)
# ('AND', left, right)
# ('OR', left, right)
# ('IMP', left, right)
# ('IFF', left, right)


# Tokenizer .takes a formula written as text and splits it into small pieces

def tokenize(s):
    s = s.replace(" ", "")
    tokens = []
    i = 0

    while i < len(s):
        if s[i].isalpha():
            name = ""
            while i < len(s) and (s[i].isalnum() or s[i] == "_"):
                name += s[i]
                i += 1
            tokens.append(name)

        elif s.startswith("<->", i):
            tokens.append("<->")
            i += 3

        elif s.startswith(">>", i):
            tokens.append(">>")
            i += 2

        elif s[i] in "~&|()":
            tokens.append(s[i])
            i += 1

        else:
            raise ValueError(f"Unknown character: {s[i]}")

    return tokens


# Parser
# Precedence:
# ~ highest
# &
# |
# >>
# <-> lowest
# does a tree structure

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return None

    def consume(self, expected=None):
        tok = self.peek()
        if expected is not None and tok != expected:
            raise ValueError(f"Expected {expected}, got {tok}")
        self.pos += 1
        return tok

    def parse(self):
        result = self.parse_iff()
        if self.peek() is not None:
            raise ValueError(f"Unexpected token: {self.peek()}")
        return result

    def parse_iff(self):
        left = self.parse_imp()
        while self.peek() == "<->":
            self.consume("<->")
            right = self.parse_imp()
            left = ("IFF", left, right)
        return left

    def parse_imp(self):
        left = self.parse_or()
        while self.peek() == ">>":
            self.consume(">>")
            right = self.parse_or()
            left = ("IMP", left, right)
        return left

    def parse_or(self):
        left = self.parse_and()
        while self.peek() == "|":
            self.consume("|")
            right = self.parse_and()
            left = ("OR", left, right)
        return left

    def parse_and(self):
        left = self.parse_not()
        while self.peek() == "&":
            self.consume("&")
            right = self.parse_not()
            left = ("AND", left, right)
        return left

    def parse_not(self):
        if self.peek() == "~":
            self.consume("~")
            return ("NOT", self.parse_not())

        if self.peek() == "(":
            self.consume("(")
            inside = self.parse_iff()
            self.consume(")")
            return inside

        tok = self.consume()
        return ("VAR", tok)


def parse_formula(s):
    return Parser(tokenize(s)).parse()


#CNF conversion

def eliminate_implications(f):
    op = f[0]

    if op == "VAR":
        return f

    if op == "NOT":
        return ("NOT", eliminate_implications(f[1]))

    if op == "AND":
        return ("AND", eliminate_implications(f[1]), eliminate_implications(f[2]))

    if op == "OR":
        return ("OR", eliminate_implications(f[1]), eliminate_implications(f[2]))

    if op == "IMP":
        # A >> B becomes ~A | B
        A = eliminate_implications(f[1])
        B = eliminate_implications(f[2])
        return ("OR", ("NOT", A), B)

    if op == "IFF":
        # A <-> B becomes (A >> B) & (B >> A)
        A = eliminate_implications(f[1])
        B = eliminate_implications(f[2])
        return ("AND",
                ("OR", ("NOT", A), B),
                ("OR", ("NOT", B), A))

    raise ValueError("Unknown operator")


def move_not_inwards(f):
    op = f[0]

    if op == "VAR":
        return f

    if op == "NOT":
        inner = f[1]

        if inner[0] == "VAR":
            return f

        if inner[0] == "NOT":
            return move_not_inwards(inner[1])

        if inner[0] == "AND":
            # ~(A & B) becomes ~A | ~B
            return ("OR",
                    move_not_inwards(("NOT", inner[1])),
                    move_not_inwards(("NOT", inner[2])))

        if inner[0] == "OR":
            # ~(A | B) becomes ~A & ~B
            return ("AND",
                    move_not_inwards(("NOT", inner[1])),
                    move_not_inwards(("NOT", inner[2])))

    if op == "AND":
        return ("AND", move_not_inwards(f[1]), move_not_inwards(f[2]))

    if op == "OR":
        return ("OR", move_not_inwards(f[1]), move_not_inwards(f[2]))

    raise ValueError("Formula should not contain implications here")


def distribute_or_over_and(f):
    op = f[0]

    if op in ["VAR", "NOT"]:
        return f

    if op == "AND":
        return ("AND",
                distribute_or_over_and(f[1]),
                distribute_or_over_and(f[2]))

    if op == "OR":
        A = distribute_or_over_and(f[1])
        B = distribute_or_over_and(f[2])

        if A[0] == "AND":
            return ("AND",
                    distribute_or_over_and(("OR", A[1], B)),
                    distribute_or_over_and(("OR", A[2], B)))

        if B[0] == "AND":
            return ("AND",
                    distribute_or_over_and(("OR", A, B[1])),
                    distribute_or_over_and(("OR", A, B[2])))

        return ("OR", A, B)

    raise ValueError("Unknown operator")


def to_cnf_manual(f):
    f = eliminate_implications(f)
    f = move_not_inwards(f)
    f = distribute_or_over_and(f)
    return f


# Convert CNF tree to clauses

def literal_to_string(f):
    if f[0] == "VAR":
        return f[1]

    if f[0] == "NOT" and f[1][0] == "VAR":
        return "~" + f[1][1]

    raise ValueError(f"Not a literal: {f}")


def get_clause(f):
    if f[0] == "OR":
        return get_clause(f[1]) | get_clause(f[2])
    return {literal_to_string(f)}


def cnf_to_clauses(f):
    if f[0] == "AND":
        return cnf_to_clauses(f[1]) + cnf_to_clauses(f[2])
    return [frozenset(get_clause(f))]


def formula_to_clauses(s):
    parsed = parse_formula(s)
    cnf = to_cnf_manual(parsed)
    return cnf_to_clauses(cnf)


#Resolution Algorithm

def complement(literal):
    if literal.startswith("~"):
        return literal[1:]
    return "~" + literal


def resolve(c1, c2):
    resolvents = set()

    for lit in c1:
        comp = complement(lit)

        if comp in c2:
            new_clause = set(c1)
            new_clause.remove(lit)

            new_clause.update(c2)
            new_clause.remove(comp)

            resolvents.add(frozenset(new_clause))

    return resolvents


def entails(belief_base_strings, query):
    clauses = []

    # Add all KB formulas
    for belief in belief_base_strings:
        clauses.extend(formula_to_clauses(belief))

    # Add negation of the query
    negated_query = "~(" + query + ")"
    clauses.extend(formula_to_clauses(negated_query))

    clauses = set(clauses)

    while True:
        new_clauses = set()
        clause_list = list(clauses)

        for i in range(len(clause_list)):
            for j in range(i + 1, len(clause_list)):
                resolvents = resolve(clause_list[i], clause_list[j])

                if frozenset() in resolvents:
                    return True

                new_clauses.update(resolvents)

        if new_clauses.issubset(clauses):
            return False

        clauses.update(new_clauses)


# BELIEF REVISION OPERATIONS
# Simple functions to work with the belief_base list from Section 2.
# The belief base stores only formulas as strings, not positions or priorities.


# EXPANSION
def expand(base, new_formula):
    return list(base) + [new_formula]


 
def find_remainder_sets(base, target):
    
    #Find all maximal subsets of base that do not entail target.

    n = len(base)
    remainder_sets = []
 
    for size in range(n, -1, -1):
        for subset in _combinations(base, size):
            subset_list = list(subset)
 
            if entails(subset_list, target):
                continue
 
            # Check maximality: adding any removed belief back would re-entail target
            is_maximal = True
            for extra in base:
                if extra not in subset_list:
                    larger = subset_list + [extra]
                    if not entails(larger, target):
                        is_maximal = False
                        break
 
            if is_maximal:
                remainder_sets.append(subset_list)
 
    return remainder_sets
 
 
def selection_function(base, remainder_sets):
    
    #Select the best remainder sets based on insertion order.

    priority = {belief: (len(base) - i) for i, belief in enumerate(base)}
 
    def score(rs):
        return sum(priority.get(b, 0) for b in rs)
 
    best_score = max(score(rs) for rs in remainder_sets)
    return [rs for rs in remainder_sets if score(rs) == best_score]
 
 
def contract(base, target):
    # If target is not entailed, no contraction needed
    if not entails(base, target):
        return list(base)
 
    remainder_sets = find_remainder_sets(base, target)
 
    # If no remainder sets found (tautology), return empty base
    if not remainder_sets:
        return []
 
    # Partial meet: select best remainder sets using the selection function
    selected = selection_function(base, remainder_sets)
 
    # Intersect selected remainder sets
    result = [belief for belief in base
              if all(belief in rs for rs in selected)]
 
    return result


# REVISION
def revise(base, new_formula):
    # Contract by the negation of the new formula
    negated = "~(" + new_formula + ")"
    contracted_base = contract(base, negated)

    # Expand with the new formula
    revised_base = expand(contracted_base, new_formula)

    return revised_base


# AGM POSTULATE TESTS
# Test the revision operation against the 5 AGM postulates.
# This version uses the string-based formulas from Section 2.


def clauses_are_unsatisfiable(clauses):
    clauses = set(clauses)

    while True:
        new_clauses = set()
        clause_list = list(clauses)

        for i in range(len(clause_list)):
            for j in range(i + 1, len(clause_list)):
                resolvents = resolve(clause_list[i], clause_list[j])

                if frozenset() in resolvents:
                    return True

                new_clauses.update(resolvents)

        if new_clauses.issubset(clauses):
            return False

        clauses.update(new_clauses)


def is_satisfiable(base):
    clauses = []
    for belief in base:
        clauses.extend(formula_to_clauses(belief))
    return not clauses_are_unsatisfiable(clauses)


def test_agm_success(base, phi):
    revised = revise(base, phi)
    result = entails(revised, phi)
    return {
        "name": "Success",
        "passed": result,
        "explanation": "After revision by phi, phi must be in the beliefs"
    }


def test_agm_inclusion(base, phi):
    revised = revise(base, phi)
    expanded = expand(base, phi)

    # Check every explicit revised belief against the expanded base.
    result = all(entails(expanded, formula) for formula in revised)
    return {
        "name": "Inclusion",
        "passed": result,
        "explanation": "Revision should produce no more consequences than simple expansion"
    }


def test_agm_vacuity(base, phi):
    negated_phi = "~(" + phi + ")"

    # If there is already a conflict, this postulate does not apply
    if entails(base, negated_phi):
        return {
            "name": "Vacuity",
            "passed": True,
            "explanation": "Not applicable - base already contradicts the new formula"
        }

    revised = revise(base, phi)
    expanded = expand(base, phi)

    # With this list-based implementation, no conflict means revision should equal expansion.
    result = revised == expanded
    return {
        "name": "Vacuity",
        "passed": result,
        "explanation": "When no conflict exists, revision should collapse to expansion"
    }


def test_agm_consistency(base, phi):
    phi_consistent = is_satisfiable([phi])

    if not phi_consistent:
        return {
            "name": "Consistency",
            "passed": True,
            "explanation": "Not applicable - the formula itself is inconsistent"
        }

    revised = revise(base, phi)
    result = is_satisfiable(revised)

    return {
        "name": "Consistency",
        "passed": result,
        "explanation": "If phi is consistent, then B*phi should be consistent too"
    }


def test_agm_extensionality(base, phi, psi):
    phi_entails_psi = entails([phi], psi)
    psi_entails_phi = entails([psi], phi)
    equivalent = phi_entails_psi and psi_entails_phi

    if not equivalent:
        return {
            "name": "Extensionality",
            "passed": True,
            "explanation": "Not applicable - the formulas are not equivalent"
        }

    revised_phi = revise(base, phi)
    revised_psi = revise(base, psi)

    result = (
        all(entails(revised_phi, formula) for formula in revised_psi)
        and all(entails(revised_psi, formula) for formula in revised_phi)
    )

    return {
        "name": "Extensionality",
        "passed": result,
        "explanation": "Equivalent inputs should give equivalent revised belief sets"
    }


def run_agm_tests(base, phi, psi=None):
    if psi is None:
        psi = phi

    tests = [
        test_agm_success(base, phi),
        test_agm_inclusion(base, phi),
        test_agm_vacuity(base, phi),
        test_agm_consistency(base, phi),
        test_agm_extensionality(base, phi, psi),
    ]

    return tests


def print_agm_results(results):
    print("AGM POSTULATE TESTS")

    for result in results:
        status = "PASS" if result["passed"] else "FAIL"
        print(f"\n{result['name']}: {status}")
        print(f"  {result['explanation']}")
