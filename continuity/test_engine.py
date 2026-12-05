import unittest
import tempfile
from pathlib import Path
from engine import State

class TestState(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.path=Path(self.tmp.name)/"state.db"
        self.s=State(self.path)
    def tearDown(self):
        self.s.close()
        self.tmp.cleanup()
    def test_recovery(self):
        self.s.add("a","Example task")
        self.s.transition("a",0,"running","Start")
        self.s.close()
        self.s=State(self.path)
        self.assertEqual(self.s.context("a")["task"]["checkpoint"],"Start")
    def test_duplicate(self):
        self.s.add("a","Example task")
        self.s.add("a","Example task")
        self.assertEqual(len(self.s.list()),1)
        with self.assertRaises(ValueError): self.s.add("a","Different")
    def test_approval(self):
        self.s.add("a","Example")
        self.s.transition("a",0,"running","Start")
        with self.assertRaises(ValueError): self.s.transition("a",1,"approved","Skip")
        self.s.transition("a",1,"review","Preview","fixture-preview")
        with self.assertRaises(ValueError): self.s.transition("a",2,"approved","Approve")
        self.s.transition("a",2,"approved","Approved","fixture-approval")
        self.s.transition("a",3,"publishing","Submitting")
        self.s.transition("a",4,"published","Verified","fixture-live")
        with self.assertRaises(ValueError): self.s.transition("a",5,"running","Repeat")
    def test_stale(self):
        self.s.add("a","Example")
        self.s.transition("a",0,"running","Start")
        with self.assertRaises(ValueError): self.s.transition("a",0,"running","Stale")
    def test_budget(self):
        self.s.add("a","Example")
        with self.assertRaises(ValueError): self.s.context("a",1)
    def test_uncertain(self):
        self.s.add("a","Example")
        self.s.transition("a",0,"running","Start")
        self.s.transition("a",1,"uncertain","Interrupted")
        with self.assertRaises(ValueError): self.s.transition("a",2,"running","Retry")
        self.s.transition("a",2,"running","Reconciled","fixture-check")
if __name__=="__main__": unittest.main()
