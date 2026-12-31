"""No survey records, stored model calls, or network access are needed."""
import unittest
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import demo
from allocations import priority, shares
from mechanism import eq, dynamics
from reproduce import preflight, ROOT
from archive import mean_vectors
from rebuild_pairs import check_study, vector, score, predictions, WIDTH

class FundingTests(unittest.TestCase):
    def test_three_shares(self):
        budgets, _ = demo.compare()
        self.assertTrue((budgets>0).all())
        np.testing.assert_allclose(budgets.sum(axis=1),1,atol=1e-12)
        for j,z in ((.5,.6),(-.01,0),(0,-.5)):
            with self.assertRaises(ValueError):
                eq(j,z)

    def test_harbor_worked_example(self):
        s, y=demo.compare()
        np.testing.assert_allclose(s[2],[7/15,.24,22/75],atol=1e-10)
        np.testing.assert_allclose(y[2],[.6054,10.7022,4.1393],rtol=0,atol=5e-5)
        self.assertTrue((y[2]>y[1]).all())
        self.assertAlmostEqual(y[3,0],y[2,0],places=9)
        self.assertTrue((y[3,1:]<=y[1,1:]+1e-9).all())
        self.assertTrue(((y[4]-y[3])*[1,-1,-1]>0).all())
        self.assertGreater(priority(demo.HARBOR)[2]@np.log(s[3]/s[4]),0)

    def test_weight_changes_rule_only(self):
        scores=demo.HARBOR.copy()
        a=priority(scores,.5)
        b=priority(scores,0)
        np.testing.assert_array_equal(scores,demo.HARBOR)
        np.testing.assert_array_equal(a[:,[0,2]],b[:,[0,2]])
        np.testing.assert_allclose(b[:,1],scores[:,2])
        self.assertFalse(np.array_equal(shares(a),shares(b)))
        with self.assertRaises(ValueError):
            priority(scores,1.1)
        with self.assertRaises(ValueError):
            shares(np.array([0,1,1]))

    def test_change_in_technology(self):
        lo=eq(0,.50)
        self.assertLess(eq(.05,.51)[0],lo[0])
        self.assertTrue(((eq(.05,.51,eta=.40)-lo)*[1,-1,-1]>0).all())

    def test_transition_path(self):
        s,y=demo.compare()
        trace=dynamics(s[2])
        np.testing.assert_allclose(trace[0,2:4],[8,8])
        np.testing.assert_allclose(trace[-1,[4,2,3]],y[2],atol=1e-5)

class DataTests(unittest.TestCase):
    def test_order(self):
        self.assertAlmostEqual(score(np.array([.3,.7]),'Q57'),.3)
        with self.assertRaises(ValueError):
            vector([.1,.8],'Q57')

    def test_missing_generation(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'in.csv'
            p.write_text('country_code,question_id,model,generation,probabilities\n')
            with self.assertRaisesRegex(ValueError,'Missing model cell'):
                predictions(p,{(1,q) for q in WIDTH},False)

    def test_mismatched_file(self):
        with self.assertRaisesRegex(ValueError,'checksum differs'):
            check_study('paired',b'invalid')
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/'gpt-5.5_scores.jsonl').write_bytes(b'invalid')
            with self.assertRaisesRegex(ValueError,'checksum'):
                mean_vectors(p,{1:'Fake'},p/'out.csv')

    def test_private_destination(self):
        with self.assertRaisesRegex(ValueError, 'OUTSIDE'):
            preflight(SimpleNamespace(out=ROOT/'internal-test-only'))

if __name__=='__main__':
    unittest.main()
