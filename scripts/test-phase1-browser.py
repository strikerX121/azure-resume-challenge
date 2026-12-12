"""Phase 1 local-only QA. All external traffic and non-GET/HEAD are blocked.
Run after build with npm preview on 127.0.0.1:4331.
python scripts/test-phase1-browser.py --artifacts <client-apps evidence directory>
No contact form is submitted, no booking or subscription is clicked.
"""
import argparse, json, hashlib, re
from pathlib import Path
from urllib.parse import urlsplit
from playwright.sync_api import sync_playwright, Error

parser=argparse.ArgumentParser()
parser.add_argument('--artifacts',required=True)
args=parser.parse_args()
E=Path(args.artifacts); E.mkdir(parents=True,exist_ok=True)
R=Path(__file__).resolve().parents[1]
BASE='http://127.0.0.1:4331'
READ='/resources/ai-copilot-staff-readiness-checklist/'
PDF='/resources/ai-copilot-staff-readiness-checklist.pdf'
paths=['/','/resources/',READ,'/services/','/contact/','/blog/good-chefs-saute-evenly-copilot-prompt-framework/','/blog/vague-prompts-fail-quietly/','/blog/how-we-built-a-logistics-platform-on-azure/','/blog/yellow-fever-vaccine-trinidad/','/work/accounting-practice-website/']
records=[]; failures=[]; errors=[]; blocked=[]; requests=[]; journeys=[]
def check(ok,detail):
    if not ok: failures.append(detail)
def guard(route):
    r=route.request; u=urlsplit(r.url)
    requests.append({'host':u.netloc,'path':u.path,'method':r.method})
    if u.scheme=='http' and u.netloc=='127.0.0.1:4331' and r.method in ['GET','HEAD'] and not u.path.startswith('/api/'):
        route.continue_()
    else:
        blocked.append({'host':u.netloc,'path':u.path,'method':r.method}); route.abort()
def context(browser,**kwargs):
    c=browser.new_context(service_workers='block',accept_downloads=True,**kwargs)
    c.route('**/*',guard); c.route_web_socket('**/*',lambda ws:ws.close())
    return c
with sync_playwright() as p:
    browser=p.chromium.launch()
    version=browser.version
    for javascript in [True,False]:
        for motion in ['no-preference','reduce']:
            for width in [320,390,768,1440]:
                c=context(browser,viewport={'width':width,'height':900},java_script_enabled=javascript,reduced_motion=motion)
                page=c.new_page(); page.on('pageerror',lambda e:errors.append(str(e)))
                for path in paths:
                    response=page.goto(BASE+path,wait_until='load')
                    page.wait_for_timeout(100)
                    # Reveal the actual page by scrolling, not by overriding styles.
                    if javascript:
                        page.evaluate("""async()=>{ for(let y=0;y<document.body.scrollHeight;y+=800){scrollTo({top:y,behavior:'instant'});await new Promise(r=>setTimeout(r,15));} scrollTo({top:0,behavior:'instant'}); }""")
                    else:
                        # Browser timers do not run in a genuinely no-JS context.
                        page.evaluate("scrollTo({top:0,behavior:'instant'})")
                    page.wait_for_timeout(150)
                    state=page.evaluate("""()=>({width:innerWidth,doc:document.documentElement.scrollWidth,h1:[...document.querySelectorAll('main h1')].map(e=>e.textContent),badLinks:[...document.querySelectorAll('main a')].filter(e=>e.getBoundingClientRect().width && (e.getBoundingClientRect().right>innerWidth+1 || e.getBoundingClientRect().left< -1)).map(e=>e.textContent.trim())})""")
                    assert response is not None
                    row={'path':path,'javascript':javascript,'motion':motion,'width':width,'status':response.status,**state}; records.append(row)
                    (E/'matrix-progress.json').write_text(json.dumps({'cases':records,'failures':failures,'errors':errors},indent=2))
                    print('Matrix',len(records),width,javascript,motion,path,flush=True)
                    check(response.status==200,str(row)+' status')
                    check(state['doc']<=width,str(row)+' overflow')
                    check(len(state['h1'])==1,str(row)+' heading')
                    check(not state['badLinks'],str(row)+' link clipping')
                    if path in ['/resources/',READ] and (width in [390,1440] and javascript and motion=='reduce' or width==320 and not javascript and motion=='reduce'):
                        name=('reading' if path==READ else 'resources')+f'-{width}-js-{javascript}.png'
                        page.screenshot(path=str(E/name),full_page=True)
                    if path in ['/blog/how-we-built-a-logistics-platform-on-azure/','/blog/yellow-fever-vaccine-trinidad/','/contact/','/services/'] and width in [390,1440] and javascript and motion=='reduce':
                        name=path.strip('/').replace('/','-')+f'-{width}.png'
                        if path=='/services/': page.locator('#copilot-enablement').scroll_into_view_if_needed()
                        page.screenshot(path=str(E/name))
                c.close()
    c=context(browser,viewport={'width':1440,'height':900})
    page=c.new_page(); page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(BASE+'/'); a=page.get_by_role('link',name='Get the staff readiness checklist',exact=True); a.click(); page.wait_for_url('**/resources/#copilot-staff-readiness')
    journeys.append({'step':'home to resources','url':page.url})
    pdf=page.get_by_role('link',name='Download the checklist (PDF)',exact=True)
    with page.expect_download() as download: pdf.click()
    d=download.value; destination=E/'actual-browser-download.pdf'; d.save_as(destination)
    check(hashlib.sha256(destination.read_bytes()).digest()==hashlib.sha256((R/'public'/PDF.lstrip('/')).read_bytes()).digest(),'Actual browser PDF download differs')
    journeys.append({'step':'actual local PDF anchor download','sha256':hashlib.sha256(destination.read_bytes()).hexdigest(),'not_claimed':'visitor saved file or email delivery'})
    page.get_by_role('link',name='Read the checklist online',exact=True).click(); page.wait_for_url('**'+READ)
    page.get_by_role('link',name='Explore AI adoption support',exact=True).click(); page.wait_for_url('**/services/#copilot-enablement')
    page.locator('#copilot-enablement').get_by_role('link',name="Discuss your team's Copilot readiness",exact=True).click(); page.wait_for_url('**/contact/')
    journeys.append({'step':'reading to service to contact','url':page.url,'subjects':page.locator('#subject option').all_text_contents(),'mail':page.locator('.fallback-address').inner_text(),'button':page.locator('#contact-form button').inner_text()})
    check(page.locator('#contact-form button').inner_text()=='Open draft in my email app','Contact button semantics')
    for slug,name in [('good-chefs-saute-evenly-copilot-prompt-framework','Get the staff readiness checklist'),('vague-prompts-fail-quietly','Read the staff readiness checklist')]:
        page.goto(BASE+'/blog/'+slug+'/'); page.get_by_role('link',name=name,exact=True).click(); journeys.append({'step':slug+' CTA','url':page.url})
    page.goto(BASE+'/resources/'); page.get_by_role('link',name='Discuss a cloud decision',exact=True).click(); page.wait_for_url('**/contact/'); journeys.append({'step':'unavailable cloud contact recovery','url':page.url})
    page.goto(BASE+'/resources/')
    focus=[]
    for n in range(50):
        page.keyboard.press('Tab')
        active=page.evaluate("""()=>({text:document.activeElement.textContent.trim(),tag:document.activeElement.tagName,href:document.activeElement.getAttribute('href'),visible:document.activeElement.matches(':focus-visible'),outline:getComputedStyle(document.activeElement).outlineStyle})""")
        if active['href'] in [PDF,READ,'/contact/']:
            focus.append(active); check(active['visible'] and active['outline']!='none','Keyboard visible focus '+str(active))
            if active['href']==PDF: page.screenshot(path=str(E/'keyboard-focus.png'))
        if len(focus)>=4: break
    check(len(focus)>=4,'Resource recovery links reachable with keyboard')
    (E/'keyboard.json').write_text(json.dumps(focus,indent=2))
    # A failed ordinary anchor is not detectable delivery UI. Keep recovery visible.
    page.goto(BASE+'/resources/'); page.route('**'+PDF,lambda r:r.abort('failed'))
    try: page.goto(BASE+PDF,timeout=10000)
    except Error as err: journeys.append({'step':'blocked PDF request','browser_error':str(err).splitlines()[0]})
    page.close(); page=c.new_page()
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(BASE+'/resources/'); c.set_offline(True)
    try: page.goto(BASE+PDF,timeout=10000)
    except Error as err: journeys.append({'step':'offline PDF request','browser_error':str(err).splitlines()[0]})
    c.set_offline(False); page.close(); page=c.new_page()
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(BASE+'/resources/')
    check('Check your inbox' not in page.locator('main').inner_text(),'False inbox state after failure')
    # Missing HTML route uses actual built generic 404; no synthetic success UI.
    page.route('**'+READ,lambda r:r.fulfill(status=404,content_type='text/html',body=(R/'dist/404.html').read_bytes()))
    response=page.goto(BASE+READ); assert response is not None
    check(response.status==404,'Missing reading route status')
    check(page.get_by_role('link',name='View available resources',exact=True).count()==1,'Missing HTML recovery')
    page.screenshot(path=str(E/'missing-html-recovery.png'))
    page.get_by_role('link',name='View available resources',exact=True).click()
    page.unroute('**'+READ)
    # This is actual output from an earlier successful missing-PDF build.
    missing=E.parent/'missing-pdf-dist/resources/index.html'
    if missing.is_file():
        page.route('**/resources/',lambda r:r.fulfill(status=200,content_type='text/html',body=missing.read_bytes()))
        page.goto(BASE+'/resources/')
        check(page.get_by_role('heading',name='The Copilot checklist is temporarily unavailable.',exact=True).is_visible(),'Known missing asset state')
        check(page.locator('a[href="'+PDF+'"]').count()==0,'Known missing asset offers broken PDF')
        page.screenshot(path=str(E/'known-missing-pdf.png'),full_page=True)
        page.get_by_role('link',name='Read the checklist online',exact=True).click(); page.wait_for_url('**'+READ)
        journeys.append({'step':'actual missing-PDF build output to validated reading recovery','url':page.url})
    else: failures.append('Missing actual missing-PDF build evidence')
    c.close(); browser.close()
check(not errors,'Page errors: '+str(errors))
check(not any('PLACEHOLDER' in r['path'] or '/webhook/' in r['path'] for r in requests),'Placeholder webhook requested')
check(not any(r['method'] not in ['GET','HEAD'] and r['host']=='127.0.0.1:4331' for r in requests),'Local form/lead write attempted')
result={'browser':version,'cases':records,'case_count':len(records),'failures':failures,'page_errors':errors,'blocked_requests':blocked,'requests':requests,'journeys':journeys,'limits':['External services blocked; no live analytics ingestion tested.','Ordinary PDF anchors do not detect browser/PDF-viewer failure or completed saving.','Missing-HTML route uses built generic 404 through local interception, not a production routing claim.','Known missing-PDF screenshot serves actual failure-build snapshot through local interception.']}
(E/'browser-results.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps({'cases':len(records),'failures':failures,'page_errors':errors,'journeys':journeys},indent=2))
assert not failures
