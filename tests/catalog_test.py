import unittest,json,re
from pathlib import Path
from html.parser import HTMLParser
R=Path(__file__).resolve().parents[1];C=json.loads((R/'catalog.json').read_text())['entries']
class Catalog(unittest.TestCase):
 def test_unique(self):self.assertEqual(len(C),len({x['id'] for x in C}))
 def test_count(self):self.assertEqual(len(C),44)
 def test_category_counts(self):self.assertEqual({k:sum(x['category']==k for x in C) for k in ['template','component','chart','calculator','animation']},{'template':10,'component':12,'chart':3,'calculator':4,'animation':15})
 def test_paths(self):
  for e in C:
   for k in [e['source'],e['preview'],*e['dependencies']]:self.assertTrue((R/k).is_file(),k)
 def test_recipes(self):
  ids={e['id'] for e in C if e['category']!='animation'}
  for p in (R/'templates').glob('*.json'):self.assertTrue(set(json.loads(p.read_text())['sections'])<=ids)
 def test_no_external_scripts(self):
  for p in [R/'index.html',*(R/'dist').glob('*.html')]:
   s=p.read_text();self.assertNotRegex(s,r'<script[^>]*\bsrc=');self.assertNotRegex(s,r'<link[^>]*\brel="stylesheet"');self.assertIn('content="noindex"',s)
 def test_no_private_packages(self):self.assertFalse(list(R.rglob('*.zip')))
if __name__=='__main__':unittest.main(verbosity=2)
