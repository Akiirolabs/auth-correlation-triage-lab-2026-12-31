import unittest,json,copy
from pathlib import Path
from detect import correlate
class DetectionTests(unittest.TestCase):
 def setUp(self): self.e=[json.loads(x) for x in Path(__file__).with_name('events.jsonl').read_text().splitlines()]
 def test_positive(self): self.assertEqual(len(correlate(self.e)),1)
 def test_below_threshold(self): self.assertEqual(correlate(self.e[1:]),[])
 def test_other_user(self): self.e[-1]['user']='other';self.assertEqual(correlate(self.e),[])
 def test_other_source(self): self.e[-1]['source']='192.0.2.11';self.assertEqual(correlate(self.e),[])
 def test_expired(self): self.e[-1]['time']='2026-12-31T12:06:00Z';self.assertEqual(correlate(self.e),[])
 def test_reorder(self): self.assertEqual(correlate(self.e),correlate(list(reversed(self.e))))
 def test_duplicate(self): self.assertEqual(correlate(self.e),correlate(self.e+self.e))
 def test_consumed(self):
  e=copy.deepcopy(self.e[-1]);e['id']='s2';self.assertEqual(len(correlate(self.e+[e])),1)
 def test_timezone_required(self):
  self.e[0]['time']='2026-12-31T12:00:00'
  with self.assertRaises(ValueError): correlate(self.e)
 def test_threshold_invalid(self):
  with self.assertRaises(ValueError): correlate(self.e,0)
if __name__=='__main__': unittest.main()
