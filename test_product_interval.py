from fractions import Fraction as F
from itertools import product
from math import prod
import random
import unittest

from product_interval import aggregate, Interval as I, Unresolved

class ProductIntervals(unittest.TestCase):
    def test_open_and_closed(self):
        a=[[I(1,2,False,True),I(2,3,True,False),I(2,2),I(1,3)]]
        c=aggregate(a,2)
        self.assertEqual((c.below,c.above,c.exact),(1,1,1))
        self.assertEqual(c.unresolved,(Unresolved((3,),I(1,3)),))
        c=aggregate([[I(1,2,False,True),I(1,2)],[I(2,2)]],4)
        self.assertEqual((c.below,c.above,c.exact,len(c.unresolved)),(1,0,0,1))
        c=aggregate([[I(2,3,True),I(2,3)],[I(2,2)]],4)
        self.assertEqual((c.below,c.above,c.exact,len(c.unresolved)),(0,1,0,1))

    def test_boundary_and_domains(self):
        self.assertEqual(aggregate([],1).exact,1)
        self.assertEqual(aggregate([[]],1).total,0)
        self.assertEqual(aggregate([[I(1,3)]],0).above,1)
        self.assertEqual(aggregate([[I(1,2)] for _ in range(1300)],0).above,1)
        self.assertEqual(aggregate([[I(1,2),I(1,3)]]*60,0).above,2**60)
        for args in [(2,1),(0,1),(1,1,True),(-1,2)]:
            with self.assertRaises(ValueError): I(*args)
        with self.assertRaises(TypeError): I(1.,2)
        with self.assertRaises(TypeError): aggregate([[None]],1)
        with self.assertRaises(TypeError): aggregate([[I(1,2)]],1.)

    def test_exhaustive_reference(self):
        rng=random.Random(60961)
        cases=0
        for dim in range(6):
            for _ in range(400):
                axes=[]
                for _ in range(dim):
                    row=[]
                    for _ in range(rng.randrange(1,5)):
                        a,b=sorted(F(rng.randint(1,12),rng.randint(1,8)) for _ in range(2))
                        row.append(I(a,b,a!=b and bool(rng.getrandbits(1)),a!=b and bool(rng.getrandbits(1))))
                    axes.append(row)
                target=F(rng.randint(1,80),rng.randint(1,16))
                c=aggregate(axes,target)
                low=high=tie=0
                remaining=[]
                for r in product(*(list(enumerate(row)) for row in axes)):
                    i=tuple(j for j,_ in r)
                    x=tuple(z for _,z in r)
                    ends=list(product(*((z.lower,z.upper) for z in x)))
                    extreme=[prod(y) for y in ends]
                    l,h=min(extreme),max(extreme)
                    lc=any(prod(y)==l and all((v!=z.lower or not z.lower_open) and
                        (v!=z.upper or not z.upper_open) for z,v in zip(x,y)) for y in ends)
                    hc=any(prod(y)==h and all((v!=z.lower or not z.lower_open) and
                        (v!=z.upper or not z.upper_open) for z,v in zip(x,y)) for y in ends)
                    if h<target or h==target and not hc: low+=1
                    elif l>target or l==target and not lc: high+=1
                    elif h==l==target: tie+=1
                    else: remaining.append(Unresolved(i,I(l,h,not lc,not hc)))
                    cases+=1
                self.assertEqual((c.below,c.above,c.exact,c.unresolved),(low,high,tie,tuple(remaining)))
        self.assertGreater(cases,60000)

if __name__=="__main__":
    unittest.main()
