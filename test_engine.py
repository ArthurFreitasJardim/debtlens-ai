import unittest
from engine import analyze, MODEL
from demo import FILES, CRITICALITY
class Tests(unittest.TestCase):
 def test_classification(self):
  for s,k in [('missing regression tests for payment','Testes'),('upgrade obsolete runtime','Infraestrutura'),('add new feature for users','Não dívida')]: self.assertEqual(MODEL.predict(s)[0],k)
 def test_demo(self):
  r=analyze(FILES,'checkout.py',CRITICALITY); self.assertEqual(r['files'],6); self.assertFalse(r['errors']); self.assertEqual(r['findings'][0]['file'],'billing.py'); self.assertTrue(any(f['category']=='Não dívida' for f in r['findings']))
 def test_reach(self):
  r=analyze(FILES,'checkout.py',CRITICALITY); f=next(f for f in r['findings'] if f['file']=='taxes.py'); self.assertEqual(set(f['affected']),{'billing.py','checkout.py','reports.py','main.py'}); self.assertTrue(f['target_match'])
 def test_scenario(self):
  a=analyze(FILES,'checkout.py',CRITICALITY); b=analyze(FILES,'theme.py',CRITICALITY); self.assertEqual(a['findings'][0]['score']-b['findings'][0]['score'],5)
 def test_cycle(self):
  r=analyze({'a.py':'import b','b.py':'import a'}); self.assertEqual(len(r['findings']),2)
 def test_syntax(self): self.assertTrue(analyze({'bad.py':'def : pass'})['errors'])
 def test_string_not_comment(self): self.assertFalse(analyze({'a.py':'x="TODO missing tests"'})['findings'])
 def test_unknown(self): self.assertEqual(analyze({'a.py':'# TODO xyzzy'})['findings'][0]['category'],'Incerto')
if __name__=='__main__': unittest.main()
