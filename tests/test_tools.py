import unittest
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'skills/chris-arb/scripts'))
from negotiate import evaluate, find

class Decisions(unittest.TestCase):
    def test_trade(self):
        self.assertEqual(evaluate("seller",100,90,5,95,110)["margin"], "5.00")
        self.assertEqual(evaluate("buyer",100,90,5,95,None)["margin"], "-15.00")
    def test_unknown(self):
        self.assertIsNone(evaluate("seller",100,90,0,95,None)["width"])
    def test_floor(self):
        self.assertEqual(evaluate("seller",100,90,5,105,103)["width"], "-2.00")
    def test_invalid(self):
        for bad in ['NaN','',-1,1.234,'Infinity',True]:
            with self.assertRaises(ValueError):
                evaluate("seller",bad,90,0,90,None)
    def test_library(self):
        self.assertIn(17,[c["id"] for c in find("ZOPA")])
        self.assertIn(9,[c["id"] for c in find("תזרים")])
if __name__=="__main__":
    unittest.main()
