# Product interval certificate

Classify combinations of strictly positive rational intervals relative to a
threshold. Whole branches are counted at once when their endpoint products
already lie on one side. Open endpoints are kept exact. There are no external
dependencies.

```python
from product_interval import Interval, aggregate

axes = [[Interval(1, 2, upper_open=True), Interval(3, 4)],
        [Interval(2, 2)]]
result = aggregate(axes, 4)
assert (result.below, result.above, result.exact) == (1, 1, 0)
```

Each axis is a finite list of alternatives. Counts refer to alternative indices,
not disjoint real sets. A result is unresolved if its interval permits equality
but is not a singleton. The model assumes independent choices and does not
assert attainability for constrained/discrete subsets inside those intervals.

Run `python -m unittest -v`. Licensed Apache-2.0.
