"""Local rendered examples; no claims of production CMS compatibility."""
import os,unittest,json,re
from pathlib import Path
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[1]
C=json.loads((R/'catalog.json').read_text())['entries']
class Browser(unittest.TestCase):
 @classmethod
 def setUpClass(c):
  c.p=sync_playwright().start();c.browser=c.p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage'],headless=True)
 @classmethod
 def tearDownClass(c):c.browser.close();c.p.stop()
 def setUp(self):
  self.ctx=self.browser.new_context(viewport={'width':1280,'height':800});self.ctx.route('**/*',lambda r:r.abort());self.page=self.ctx.new_page();self.err=[];self.page.on('pageerror',lambda e:self.err.append(str(e)))
 def tearDown(self):self.ctx.close()
 def load(self,file):self.page.set_content((R/file).read_text(),wait_until='load');self.assertEqual(self.err,[])
 def no_overflow(self):self.assertTrue(self.page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'),self.page.evaluate('[document.documentElement.scrollWidth,innerWidth]'))
 def test_gallery_filter(self):
  self.load('index.html');self.page.locator('[data-filter]').fill('strategy');self.assertEqual(self.page.locator('[data-search]:visible').count(),1);self.page.locator('[data-filter]').fill('');self.assertEqual(self.page.locator('[data-search]:visible').count(),29)
 def test_theme(self):
  self.load('dist/market-workspace.html');b=self.page.locator('[data-theme-toggle]');self.assertEqual(b.get_attribute('aria-pressed'),'true');b.click();self.assertEqual(self.page.locator('body').get_attribute('data-theme'),'light');b.click();self.assertEqual(b.get_attribute('aria-pressed'),'true')
 def test_payoff(self):
  self.load('dist/demo-payoff.html');f=self.page.locator('[data-calculator]');o=f.locator('output');self.assertIn('125',o.inner_text());f.locator('input').nth(0).fill('90');self.assertIn('-₹125',o.inner_text());f.locator('input').nth(2).fill('100');self.assertIn('Invalid input',o.inner_text());f.locator('button').click();self.page.wait_for_function("document.querySelector('output').textContent.includes('125') && !document.querySelector('output').textContent.includes('Invalid')")
 def test_risk(self):
  self.load('dist/demo-risk.html');f=self.page.locator('[data-calculator]');self.assertIn('166',f.locator('output').inner_text());f.locator('input').nth(3).fill('250');self.assertIn('Invalid input',f.locator('output').inner_text());f.locator('input').nth(3).fill('');self.assertIn('Invalid input',f.locator('output').inner_text())
 def test_compound(self):
  self.load('dist/demo-compound.html');f=self.page.locator('[data-calculator]');f.locator('input').nth(1).fill('0');self.assertIn('10,000',f.locator('output').inner_text())
 def test_cost(self):
  self.load('dist/demo-cost.html');f=self.page.locator('[data-calculator]');self.assertIn('6,088',f.locator('output').inner_text());f.locator('input').nth(3).fill('200');self.assertIn('6,288',f.locator('output').inner_text())
 def test_replay(self):
  self.load('dist/demo-price-replay.html');self.page.locator('[data-replay]').click();self.assertIn('102',self.page.locator('output').inner_text())
 def test_faq_keyboard(self):
  self.load('dist/demo-faq.html');s=self.page.locator('summary').first;s.focus();self.page.keyboard.press('Enter');self.assertTrue(s.evaluate('e=>e.parentElement.open'))
 def test_reduced_motion(self):
  self.page.emulate_media(reduced_motion='reduce');self.load('dist/motion-lab.html');self.page.locator('[data-effect]').first.click();self.assertIn('disabled',self.page.locator('[data-motion-status]').first.inner_text());self.assertEqual(self.page.evaluate('document.getAnimations().length'),0)
 def test_stop(self):
  self.load('dist/motion-lab.html');self.page.locator('[data-effect]').first.click();self.page.locator('[data-stop]').click();self.assertEqual(self.page.evaluate('document.getAnimations().length'),0)
 def test_keyboard_focus(self):
  self.load('index.html');self.page.keyboard.press('Tab');self.assertEqual(self.page.evaluate('document.activeElement.className'),'skip');self.assertNotEqual(self.page.locator('.skip').evaluate('e=>getComputedStyle(e).outlineStyle'),'none')
 def test_all_effects(self):
  self.load('dist/motion-lab.html')
  for b in self.page.locator('[data-effect]').all():
   b.click();self.assertIn('Played',b.locator('..').locator('[data-motion-status]').inner_text())
  self.assertEqual(self.err,[])
 def test_no_js_risk(self):
  c=self.browser.new_context(java_script_enabled=False);p=c.new_page();p.set_content((R/'dist/demo-risk.html').read_text());self.assertIn('not guaranteed',p.locator('main').inner_text());self.assertIn('Enable JavaScript',p.locator('output').inner_text());c.close()

def add(e,w):
 def run(self):
  self.page.set_viewport_size({'width':w,'height':800});self.load(e['preview']);self.no_overflow();self.assertEqual(self.err,[])
 return run
for e in C:
 if e['category']=='template':
  for w in (320,768,1440):setattr(Browser,'test_layout_'+e['id'].replace('-','_')+'_'+str(w),add(e,w))
if __name__=='__main__':unittest.main(verbosity=2)
