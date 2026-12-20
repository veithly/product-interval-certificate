# Correctness

All factors are strictly positive, so multiplying endpoints gives the product
infimum and supremum; an endpoint is missing exactly when at least one chosen
factor's corresponding endpoint is open. For a union of alternatives on one
axis the global endpoint is missing only if all alternatives tied there are
open. The suffix arrays compute these endpoints and the number of index tuples.
At a branch, a strict endpoint comparison classifies all suffix tuples together;
otherwise the branch is split into disjoint index cases. An unpruned leaf returns
the exact product envelope. The original Cartesian cardinality is checked in
the return value. Work is proportional to visited prefixes and emitted
unresolved tuples, with worst case exhaustive.
