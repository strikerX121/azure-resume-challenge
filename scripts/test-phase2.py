"""The thirteen approved Phase 2 acceptance gates. Run after build and browser QA.
python scripts/test-phase2.py --artifacts <sanitized evidence directory>
External products are read-only GET evidence, never transactions.
"""
import argparse, hashlib, html, json, re, subprocess, unittest
from pathlib import Path
from html.parser import HTMLParser
parser=argparse.ArgumentParser(); parser.add_argument('--artifacts',required=True); args=parser.parse_args()
ROOT=Path(__file__).resolve().parents[1]; E=Path(args.artifacts)
COPY=json.loads((ROOT/'tests/fixtures/phase2-copy.json').read_text(encoding='utf-8'))
ROUTES=['/','/services/','/automations/','/capabilities/','/work/','/work/sassi/','/work/qualitech/','/work/3-stripes-tech/','/contact/']
BASE='c3d90b66142f6be7069c75adceb1633943261d4b'
def norm(s): return ' '.join(s.split())
class DOM(HTMLParser):
 def __init__(self,s):
  super().__init__(convert_charrefs=True); self.parts=[]; self.links=[]; self.ids=[]; self.skip=0; self.feed(s)
 def handle_starttag(self,tag,attrs):
  t=tag; a=dict(attrs)
  if t in ['style','script']: self.skip+=1
  if t=='a': self.links.append(a)
  if 'id' in a:self.ids.append(a['id'])
 def handle_endtag(self,tag):
  t=tag
  if t in ['style','script']:self.skip-=1
 def handle_data(self,data):
  if not self.skip:self.parts.append(data)
 @property
 def text(self):return norm(' '.join(self.parts))
def path(route):return ROOT/'dist'/('index.html' if route=='/' else route.strip('/')+'/index.html')
RAW={r:path(r).read_text(encoding='utf-8') for r in ROUTES}; DOC={r:DOM(s) for r,s in RAW.items()}
ASSIGN={'C01':['/','/work/'],'C02':['/services/'],'C03':['/services/'],'C04':['/services/'],'C05':['/services/'],'C05A':['/automations/'],'C05B':['/capabilities/'],'C06':['/','/work/','/capabilities/'],'C06S':['/work/sassi/'],'C06Q':['/work/qualitech/'],'C06E':['/work/3-stripes-tech/'],'C07S':['/work/sassi/'],'C07Q':['/work/qualitech/'],'C07E':['/work/3-stripes-tech/'],'C08':['/work/'],'C09':['/services/'],'C09A':['/capabilities/','/services/'],'C10':['/services/'],'C11':['/contact/'],'C11A':['/contact/']}
def entries(block,route):
 for item in COPY[block]:
  if block=='C09A' and (item['label'].startswith('Delivery') != (route=='/capabilities/')):continue
  yield item
class Phase2(unittest.TestCase):
 def test_P2_01_exact_blocks_and_mapping(self):
  results=[]
  for block,routes in ASSIGN.items():
   for route in routes:
    for item in entries(block,route):
     expected=item['text']; ok=any(a.get('href')==expected for a in DOC[route].links) if item['label']=='Href' else norm(expected) in DOC[route].text
     results.append({'block':block,'route':route,'label':item['label'],'exact':ok})
  (E/'exact-copy.json').write_text(json.dumps(results,indent=2))
  self.assertFalse([r for r in results if not r['exact']])
  for old in ['Available for new projects','Two ways to work together']:self.assertNotIn(old,DOC['/'].text)
  for route,old in [('/work/qualitech/','No six-month implementation'),('/automations/','A working session maps it'),('/capabilities/','Qualitech does not have an IT department; they have ARC')]:self.assertNotIn(old,DOC[route].text)
 def test_P2_02_service_decisions(self):
  for field in ['Who this is for','What this is not','What to send','Initial conversation','Next decision']:self.assertIn(field,DOC['/services/'].text)
  self.assertIn('it may map the process',DOC['/services/'].text); self.assertIn('Only the tasks we agree are included.',DOC['/services/'].text)
  self.assertEqual(len(re.findall(r'"@type":"ListItem","position":\d,"item":\{"@type":"Service"',RAW['/services/'])),4)
 def test_P2_03_operational_journey(self):
  j=json.loads((E/'browser/browser-results.json').read_text()); self.assertTrue(j['journeys']['operational']); self.assertTrue(j['journeys']['case_boundaries'])
 def test_P2_04_specialist_journey(self):
  j=json.loads((E/'browser/browser-results.json').read_text()); self.assertTrue(j['journeys']['specialist']); self.assertIn('Specialist contracting',DOC['/contact/'].text)
 def test_P2_05_clinic_journey(self):
  for r in ['/','/work/','/services/','/work/3-stripes-tech/','/contact/']:
   self.assertTrue(any(a.get('href')=='https://www.3stripestech.com/signup' for a in DOC[r].links),r)
  links=json.loads((E/'links.json').read_text()); self.assertFalse([x for x in links if x['status']!=200])
  self.assertTrue(json.loads((E/'browser/browser-results.json').read_text())['journeys']['clinic'])
 def test_P2_06_proof_qualifications_and_credits(self):
  for r in ['/','/work/','/capabilities/']:
   for item in COPY['C06']:
    if item['label'].endswith(('description','status')):self.assertIn(norm(item['text']),DOC[r].text)
  for r,names in [('/work/sassi/',['Naeem','Rakib Hasan','team-delivered n8n']),('/work/qualitech/',['Hamza Syed','Rakib Hasan']),('/work/3-stripes-tech/',['Naeem Hasan','Rakib Hasan'])]:
   for name in names:self.assertIn(name,DOC[r].text)
 def test_P2_07_permission_and_privacy(self):
  for r,s in RAW.items():
   self.assertNotRegex(s,r'C:/Users|permission pending|C0[1-9]\.'); self.assertNotIn('redacted sample',DOC[r].text.lower())
  self.assertEqual((ROOT/'dist/work/accounting-practice-website/index.html').read_bytes(),(E/'baseline-dist/work/accounting-practice-website/index.html').read_bytes())
 def test_P2_08_links_fragments_schema(self):
  for id in ['workflow-consultation','copilot-enablement']:self.assertEqual(DOC['/services/'].ids.count(id),1)
  self.assertFalse(any(a.get('href')=='/shop/' for a in DOC['/automations/'].links))
  self.assertFalse(json.loads((E/'browser/browser-results.json').read_text())['fragment_failures'])
  for route,s in RAW.items():
   old=(E/'baseline-dist'/path(route).relative_to(ROOT/'dist')).read_text(encoding='utf-8')
   self.assertEqual(s.count('"@type":"Offer"'),old.count('"@type":"Offer"'))
 def test_P2_09_accessibility_browser_layout(self):
  j=json.loads((E/'browser/browser-results.json').read_text()); self.assertEqual(j['case_count'],144); self.assertFalse(j['failures']); self.assertFalse(j['page_errors']); self.assertTrue(j['keyboard'])
 def test_P2_10_contact_no_submission(self):
  source=(ROOT/'src/pages/contact.astro').read_text(encoding='utf-8'); old=subprocess.check_output(['git','show',BASE+':src/pages/contact.astro'],cwd=ROOT,text=True)
  for pattern in [r'<form.*?</form>',r'<script>.*?</script>']:
   a=re.search(pattern,source,re.S); b=re.search(pattern,old,re.S)
   self.assertIsNotNone(a); self.assertIsNotNone(b)
   assert a is not None and b is not None
   self.assertEqual(a.group(),b.group())
  self.assertIn('Nothing is sent from this page',DOC['/contact/'].text)
  self.assertFalse(json.loads((E/'browser/browser-results.json').read_text())['write_attempts'])
 def test_P2_11_protected_manifest_scope(self):
  before=json.loads((E/'source-before.json').read_text()); changed=[]
  for p,h in before.items():
   f=ROOT/p
   if not f.exists() or hashlib.sha256(f.read_bytes()).hexdigest()!=h:changed.append(p)
  allowed={'src/pages/index.astro','src/pages/services.astro','src/pages/automations.astro','src/pages/capabilities.astro','src/pages/work/index.astro','src/pages/work/sassi.astro','src/pages/work/qualitech.astro','src/pages/work/3-stripes-tech.astro','src/pages/contact.astro','src/components/CollaborationGuidance.astro','scripts/test-portfolio-batch-a.py','scripts/test-portfolio-catalogue-expansion.py','scripts/test-portfolio-batch-a-browser.py','scripts/test-emr-referral.py','tests/phase1-readiness.test.mjs'}
  allowed.add('scripts/test-contact-funnel.py')
  allowed.add('public/llms.txt')
  self.assertFalse(set(changed)-allowed)
  old_llms=subprocess.check_output(['git','show',BASE+':public/llms.txt'],cwd=ROOT,text=True)
  new_llms=(ROOT/'public/llms.txt').read_text(encoding='utf-8')
  selected=r'- \[SASSI Logistics Platform\].*?(?=- \[LT Accounting Services\])'
  self.assertEqual(re.sub(selected,'',new_llms,flags=re.S),re.sub(selected,'',old_llms,flags=re.S))
  after={p:hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in before if p not in allowed}
  (E/'protected-after.json').write_text(json.dumps(after,indent=2))
  for p in (E/'baseline-dist').rglob('*.html'):
   rel=p.relative_to(E/'baseline-dist'); route='/' if str(rel)=='index.html' else '/'+rel.parent.as_posix()+'/'
   if route not in ROUTES:self.assertEqual((ROOT/'dist'/rel).read_bytes(),p.read_bytes(),str(rel))
 def test_P2_12_decoded_content_and_dates(self):
  for s in RAW.values():self.assertNotRegex(html.unescape(s),r'\u2014|&(?:mdash|\#8212|\#x2014);|\\u2014')
  for block,items in COPY.items():
   for item in items:self.assertNotRegex(item['text'],r'\u2014|No six-month implementation')
  for route in ['/work/sassi/','/work/qualitech/','/work/3-stripes-tech/']:
   prior=(E/'baseline-dist'/path(route).relative_to(ROOT/'dist')).read_text(encoding='utf-8')
   self.assertEqual(re.findall(r'"datePublished":"[^"]+"',RAW[route]),re.findall(r'"datePublished":"[^"]+"',prior))
  llms=norm((ROOT/'dist/llms.txt').read_text(encoding='utf-8'))
  for item in COPY['C06']:
   if item['label'].endswith(('description','status')):self.assertIn(norm(item['text']),llms)
 def test_P2_13_local_candidate_release_boundary(self):
  self.assertEqual(subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip(),'preview/portfolio-phase2-20261215')
  self.assertEqual(subprocess.check_output(['git','merge-base',BASE,'HEAD'],cwd=ROOT,text=True).strip(),BASE)
  for name in ['build.log','verify.log','test-results.json'] :self.assertTrue((E/'candidate'/name).is_file(),name)
  self.assertFalse([r for r in json.loads((E/'candidate/test-results.json').read_text()) if r['exit_code'] != 0])
if __name__=='__main__':unittest.main(argv=['phase2'],verbosity=2)
