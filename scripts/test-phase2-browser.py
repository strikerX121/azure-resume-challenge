"""Guarded Phase 2 browser matrix and buyer paths. Never submits a form.
All external traffic, APIs, websockets and non-GET/HEAD requests are blocked.
"""
import argparse,json
from pathlib import Path
from urllib.parse import urlsplit,urljoin
from playwright.sync_api import sync_playwright
parser=argparse.ArgumentParser();parser.add_argument('--artifacts',required=True);args=parser.parse_args()
E=Path(args.artifacts);E.mkdir(parents=True,exist_ok=True)
BASE='http://127.0.0.1:4331'
paths=['/','/services/','/automations/','/capabilities/','/work/','/work/sassi/','/work/qualitech/','/work/3-stripes-tech/','/contact/']
records=[];failures=[];errors=[];blocked=[];write_attempts=[];fragment_failures=[];keyboard=[];journeys={}
def check(ok,message):
 if not ok:failures.append(message)
def guard(route):
 r=route.request;u=urlsplit(r.url)
 if r.method not in ['GET','HEAD']:write_attempts.append({'method':r.method,'host':u.netloc,'path':u.path})
 if u.scheme=='http' and u.netloc=='127.0.0.1:4331' and r.method in ['GET','HEAD'] and not u.path.startswith('/api/'):
  route.continue_()
 else:blocked.append({'host':u.netloc,'path':u.path,'method':r.method});route.abort()
def context(browser,**kw):
 c=browser.new_context(service_workers='block',**kw);c.route('**/*',guard);c.route_web_socket('**/*',lambda ws:ws.close());return c
with sync_playwright() as p:
 browser=p.chromium.launch();version=browser.version
 for javascript in [True,False]:
  for motion in ['no-preference','reduce']:
   for width in [320,390,768,1440]:
    c=context(browser,viewport={'width':width,'height':900},java_script_enabled=javascript,reduced_motion=motion)
    page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
    for path in paths:
     response=page.goto(BASE+path,wait_until='load')
     assert response is not None
     if javascript:page.evaluate("""async()=>{for(let y=0;y<document.body.scrollHeight;y+=700){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,15));}scrollTo({top:0,behavior:'instant'});} """)
     page.wait_for_timeout(120)
     state=page.evaluate("""()=>({doc:document.documentElement.scrollWidth,h1:document.querySelectorAll('main h1').length,clipped:[...document.querySelectorAll('main a,main p,main h2,main h3')].filter(e=>{let b=e.getBoundingClientRect();return b.width&&(b.left< -1||b.right>innerWidth+1)}).map(e=>e.textContent.trim().slice(0,80)),hiddenBoundaries:[...document.querySelectorAll('#workflow-consultation p,.buyer-chooser p')].filter(e=>getComputedStyle(e).visibility==='hidden'||getComputedStyle(e).opacity==='0').length,unlabelled:[...document.querySelectorAll('main input,main select,main textarea')].filter(e=>!e.labels?.length&&!e.getAttribute('aria-label')).length,links:[...document.querySelectorAll('main a[href*="#"]')].map(e=>e.getAttribute('href'))})""")
     row={'route':path,'javascript':javascript,'motion':motion,'width':width,'status':response.status,**state};records.append(row)
     if not javascript:
      invisible=page.locator('main').evaluate("""e=>[...e.querySelectorAll('h1,h2,h3,p,a')].filter(x=>x.textContent.trim()&&(()=>{let n=x;while(n){if(getComputedStyle(n).opacity==='0'||getComputedStyle(n).visibility==='hidden')return true;n=n.parentElement;}return false})()).map(x=>x.textContent.trim().slice(0,70))""")
      row['no_js_hidden']=invisible;check(not invisible,f'{path} {width}px no-JS hidden text: {invisible}')
     check(response.status==200,f'{row} status');check(state['doc']<=width,f'{row} overflow');check(state['h1']==1,f'{row} h1');check(not state['clipped'],f'{row} clipped');check(not state['hiddenBoundaries'],f'{row} hidden boundaries');check(not state['unlabelled'],f'{row} labels')
     for href in state['links']:
      u=urlsplit(urljoin(BASE+path,href))
      if u.netloc!='127.0.0.1:4331':continue
      # Static output is checked through a real GET, including cross-page fragments.
      target=page if u.path==path else c.new_page()
      if target!=page:target.goto(BASE+u.path,wait_until='load')
      if target.locator('[id="'+u.fragment+'"]').count()!=1:fragment_failures.append({'from':path,'href':href})
      if target!=page:target.close()
     if javascript and motion=='reduce' and width in [390,1440]:
      slug=path.strip('/').replace('/','-') or 'home'
      if path in ['/','/work/']:target=page.locator('.buyer-chooser')
      elif path=='/services/':target=page.locator('#workflow-consultation')
      elif path=='/contact/':target=page.locator('section[aria-labelledby="enquiry-preparation"]')
      elif path.startswith('/work/'):
       context_name='work-'+path.strip('/').split('/')[-1]+'-cta'
       target=page.locator('section:has(a[data-track-context="'+context_name+'"])')
      else:target=page.locator('main section').last
      # Element screenshots taller than the viewport can paint a fixed header
      # across their middle. Capture real viewports with measured clearance.
      target.evaluate("e=>scrollTo({top:e.getBoundingClientRect().top+scrollY-88,behavior:'instant'})")
      page.wait_for_timeout(120);page.screenshot(path=str(E/f'{slug}-{width}-detail.png'))
      page.evaluate("scrollTo({top:0,behavior:'instant'})");page.wait_for_timeout(150)
      page.screenshot(path=str(E/f'{slug}-{width}.png'),full_page=True,mask=[page.locator('img[alt^="SASSI client portal"],img[alt^="SASSI admin portal"]')])
      if path=='/work/qualitech/':
       page.evaluate("scrollTo({top:0,behavior:'instant'})");page.screenshot(path=str(E/f'qualitech-opening-{width}.png'))
     (E/'matrix-progress.json').write_text(json.dumps({'case_count':len(records),'failures':failures,'page_errors':errors},indent=2))
    c.close()
 c=context(browser,viewport={'width':1440,'height':900},reduced_motion='reduce');page=c.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(BASE+'/');page.get_by_role('link',name='Explore help with a process',exact=True).click();page.wait_for_url('**/services/#workflow-consultation');check(page.locator('#workflow-consultation').is_visible(),'Workflow anchor visibility');page.locator('#workflow-consultation').get_by_role('link',name='Describe one process',exact=True).click();page.wait_for_url('**/contact/');journeys['operational']=page.url==BASE+'/contact/'
 page.goto(BASE+'/work/');page.locator('.buyer-chooser').get_by_role('link',name='Discuss help for your team',exact=True).click();page.wait_for_url('**/contact/');journeys['specialist']=page.locator('#subject option[value="Specialist contracting"]').count()==1
 case_paths=[]
 for route,label in [('/work/sassi/','See what process support includes'),('/work/qualitech/','See what process support includes')]:
  page.goto(BASE+route);page.get_by_role('link',name=label,exact=True).click();page.wait_for_url('**/services/#workflow-consultation');case_paths.append(page.url)
 journeys['case_boundaries']=len(case_paths)==2;journeys['case_urls']=case_paths
 page.goto(BASE+'/work/3-stripes-tech/');closing=page.get_by_role('heading',name='Need clinic software or help building a system?',exact=True).locator('..');hrefs=closing.locator('a').evaluate_all('(aa)=>aa.map(a=>({href:a.getAttribute("href"),target:a.getAttribute("target")}))');journeys['clinic']=hrefs[0]['href']=='https://www.3stripestech.com/signup' and hrefs[2]['href']=='https://www.3stripestech.com/contact';journeys['clinic_links']=hrefs
 page.goto(BASE+'/');
 for n in range(70):
  page.keyboard.press('Tab');active=page.evaluate("""()=>({href:document.activeElement.getAttribute('href'),text:document.activeElement.textContent.trim(),visible:document.activeElement.matches(':focus-visible'),outline:getComputedStyle(document.activeElement).outlineStyle})""")
  if active['href'] in ['/services/#workflow-consultation','https://www.3stripestech.com/signup']:
   keyboard.append(active);check(active['visible'] and active['outline']!='none','Missing visible keyboard focus '+str(active));page.screenshot(path=str(E/f'keyboard-{len(keyboard)}.png'))
  if len(keyboard)>=2:break
 check(len(keyboard)>=2,'Chooser not keyboard reachable')
 # DOM contact preservation only: do not fill, click submit, open mail or schedule.
 page.goto(BASE+'/contact/');check(page.locator('#contact-form button').inner_text()=='Open draft in my email app','Compose disclosure');check(page.locator('#form-status').inner_text()=='','Initial sent state')
 c.close();browser.close()
check(not fragment_failures,'Fragment failures '+str(fragment_failures));check(not errors,'Page errors '+str(errors));check(not write_attempts,'Non-GET requests attempted '+str(write_attempts))
result={'browser':version,'case_count':len(records),'cases':records,'failures':failures,'page_errors':errors,'blocked_requests':blocked,'write_attempts':write_attempts,'fragment_failures':fragment_failures,'keyboard':keyboard,'journeys':journeys,'limitations':['External scripts and analytics blocked before navigation. No ingestion, lead, booking, account or payment tested.','Accessibility checks are bounded DOM, keyboard, layout and visual QA, not WCAG certification.']}
(E/'browser-results.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps({k:v for k,v in result.items() if k not in ['cases','blocked_requests']},indent=2));assert not failures
