"""Classify finite families of products of positive exact-rational intervals."""
from dataclasses import dataclass
from fractions import Fraction
from math import prod

@dataclass(frozen=True)
class Interval:
    lower: Fraction
    upper: Fraction
    lower_open: bool = False
    upper_open: bool = False

    def __post_init__(self):
        for name in ("lower", "upper"):
            value = getattr(self, name)
            if not isinstance(value, (int, Fraction)):
                raise TypeError("interval bounds must be int or Fraction")
            object.__setattr__(self, name, Fraction(value))
        if not 0 < self.lower <= self.upper:
            raise ValueError("expected finite positive ordered bounds")
        if self.lower == self.upper and (self.lower_open or self.upper_open):
            raise ValueError("singleton interval must be closed")

@dataclass(frozen=True)
class Unresolved:
    choices: tuple[int, ...]
    envelope: Interval

@dataclass(frozen=True)
class Certificate:
    below: int
    above: int
    exact: int
    unresolved: tuple[Unresolved, ...]

    @property
    def total(self):
        return self.below + self.above + self.exact + len(self.unresolved)

def aggregate(axes, target):
    """Count index tuples strictly below, strictly above, or permitting equality.

    Returns exact singleton ties separately. Other tuples whose product envelope
    contains target are returned with their indices and exact envelopes.
    Counts concern index tuples, not disjoint numerical sets.
    """
    if not isinstance(target,(int,Fraction)):
        raise TypeError("target must be int or Fraction")
    axes = tuple(tuple(row) for row in axes)
    if any(not row for row in axes):
        return Certificate(0,0,0,())
    if any(not isinstance(a,Interval) for row in axes for a in row):
        raise TypeError("each axis choice must be an Interval")
    size = [1]*(len(axes)+1)
    low = [Fraction(1)]*(len(axes)+1)
    high = low.copy()
    low_open, high_open = [False]*(len(axes)+1), [False]*(len(axes)+1)
    # Bounds on a positive product use the simultaneous endpoint choices.
    for i in reversed(range(len(axes))):
        row=axes[i]
        a,b=min(x.lower for x in row),max(x.upper for x in row)
        size[i]=size[i+1]*len(row)
        low[i],high[i]=low[i+1]*a,high[i+1]*b
        low_open[i]=low_open[i+1] or all(x.lower_open for x in row if x.lower==a)
        high_open[i]=high_open[i+1] or all(x.upper_open for x in row if x.upper==b)
    below=above=exact=0
    unresolved=[]
    stack=[(0,Fraction(1),Fraction(1),False,False,())]
    while stack:
        i,a,b,ao,bo,choices = stack.pop()
        l,h=a*low[i],b*high[i]
        if h<target or (h==target and (bo or high_open[i])):
            below+=size[i]
        elif l>target or (l==target and (ao or low_open[i])):
            above+=size[i]
        elif l==h==target:
            exact+=size[i]
        elif i==len(axes):
            unresolved.append(Unresolved(choices,Interval(a,b,ao,bo)))
        else:
            stack.extend((i+1,a*x.lower,b*x.upper,ao or x.lower_open,
                          bo or x.upper_open,choices+(j,))
                         for j,x in reversed(tuple(enumerate(axes[i]))))
    result=Certificate(below,above,exact,tuple(unresolved))
    assert result.total==prod(map(len,axes))
    return result
