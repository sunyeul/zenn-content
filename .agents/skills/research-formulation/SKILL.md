---
name: research-formulation
description: Formalize a research question, derive a result, seek a counterexample or generalize a model for a paper, notebook or article. Use for mathematical claims, not literature surveys or benchmark execution.
---

# From a concrete case to a claim

Start with the smallest case that exposes the decision. If the user supplies a formulation, keep its notation and test the disputed step first.

## What must be preserved?

Define the inputs, what is observable at each decision, feasible actions, goal and comparison target. Introduce symbols with their domains and units as needed. State the order of decisions and quantifiers. Distinguish the full information available to an evaluator from the information a proposed rule may use.

Ask whether the claim concerns an exact value, the full set of optimizers, one valid choice, or an approximation within a stated tolerance. Clarify ties and degenerate cases such as empty clusters or zero weight when relevant.

## Derive or refute

- Derive the claim from explicit assumptions. Mark which steps need an extra condition. Separate existence from uniqueness, a sufficient construction from a minimality claim, and the objective from the algorithm used to optimize it.
- For a generalization, recover the original case and relax one assumption at a time. Try to break the claim by holding its observable inputs fixed and varying the hidden state. A valid counterexample refutes a universal claim. A bounded search proves only what its complete coverage warrants.
- For example, suppose a deterministic policy sees only a summary T(s). Let A*(s) be the set of optimal actions at state s. For each attainable summary z, a single action must belong to every A*(s) with T(s) = z. For finite action sets this suffices by selecting a common action per group. Different optimal sets can still overlap. With three or more states, pairwise overlap alone can miss an empty total intersection.

Report the strongest supported statement, assumptions, derivation or witness, and the remaining gap. When a numerical check is useful, specify a reference calculation and a failure criterion. Keep conjectures distinct from proved statements. A formulation can stand alone without an experiment or article.
