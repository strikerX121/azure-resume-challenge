"""Offline emitted-HTML regressions for the catalogue expansion batch. Build first.

Covers the three owner-approved changes of 30 November 2026:
  1. /work/qualitech leads with Antonio and credits actual contributors.
  2. Named accounting case with authentic public screenshot and link.
  3. /automations excludes catalogue flows #5 and #10 and funnels to /contact.
"""
import hashlib
import importlib.util
from pathlib import Path
import re
import subprocess
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('batch_a', ROOT / 'scripts' / 'test-portfolio-batch-a.py')
assert spec is not None and spec.loader is not None
batch_a = importlib.util.module_from_spec(spec)
spec.loader.exec_module(batch_a)
Page = batch_a.Page

TEAM_NAMES = r'(?i)\b(Hamza|Rakib|Naeem|Syed|Hasan)\b'
PRIVATE_IDENTIFIERS = r'(?i)\bLeslie\b|\bThomas\b|Dichelle|L\. John|securefilepro|\bDrake\b|[\w.+-]+@ltaccountingservices'


def raw(route):
    return (ROOT / 'dist' / route / 'index.html').read_text(encoding='utf-8')


class CatalogueExpansion(unittest.TestCase):
    def test_qualitech_leadership_attribution_and_status(self):
        p = Page('work/qualitech')
        self.assertIn('Hamza Syed on automation and portal development', p.visible)
        self.assertIn('Rakib Hasan on UI/UX and portal design', p.visible)
        self.assertIn('I lead scoping, architecture', p.visible)
        self.assertNotIn('Three people. One engagement.', p.visible)
        self.assertNotIn('The Team', p.visible)
        self.assertIn('Antonio-led, team-delivered client work', p.visible)
        self.assertNotRegex(p.visible, r'(?i)every workflow|every module|single sprint|replaced manual sales chase-up entirely|call logging in production|departments automated')
        statuses = dict(re.findall(r'<h3\b[^>]*>([^<]+)</h3>\s*<span\b[^>]*>([^<]+)</span>', raw('work/qualitech')))
        self.assertEqual(statuses, {
            'Website Rebuild': 'Delivered', 'Operations Automation': 'Active',
            'Sales Automation': 'Active', 'Marketing Automation': 'Active',
            'Qiara AI Voice Calling': 'In Development', 'QT Digital Portal': 'In Development',
            'HR Module': 'In Development',
        })
        # Real client-delivery content stays.
        for text in ['Website Rebuild', 'Operations Automation', 'Sales Automation', 'Marketing Automation',
                     'Qiara AI Voice Calling', 'QT Digital Portal', 'HR Module', 'Delivered',
                     'In Development', 'Centralise first. Automate second.', 'The Client', 'The Problem']:
            self.assertIn(text, p.visible)
        self.assertTrue(any(a.get('href') == '/contact/' and a.get('data-track-context') == 'work-qualitech-cta' for a in p.links))

    def test_accounting_case_study(self):
        route = 'work/accounting-practice-website'
        p = Page(route)
        html = raw(route)
        self.assertNotRegex(html, TEAM_NAMES)
        # Owner-confirmed December 3, 2026: exact approved attribution, once, as
        # the testimonial figcaption only. No other private identifier allowed.
        approved = re.compile(r'(<figcaption\b[^>]*>)Leslie Thomas, LT Accounting Services(</figcaption>)')
        self.assertEqual(len(approved.findall(html)), 1)
        self.assertNotRegex(approved.sub(r'\1\2', html), PRIVATE_IDENTIFIERS)
        self.assertIn('LT Accounting Services', p.visible)
        for text in ['Client reviews section', 'Homepage notice the client controls', 'Tax checklist heading hierarchy',
                     'Terms of Service in the Client Centre', 'Qualification wording', 'Annual Filing Season Program',
                     'Antonio-led, team-delivered client work', 'Delivered with my team']:
            self.assertIn(text, p.visible)
        # No invented metrics, consent or endorsement language.
        self.assertNotRegex(p.visible, r'(?i)\d+%|stars?\b|verified customer|with permission|consent|testimonial from')
        work = [s for s in p.schemas if s.get('@type') == 'CreativeWork']
        self.assertEqual(len(work), 1)
        self.assertEqual(work[0]['url'], 'https://www.antoniocumberbatch.com/work/accounting-practice-website/')
        self.assertEqual(work[0]['creator']['name'], 'Antonio Cumberbatch')
        crumbs = [s for s in p.schemas if s.get('@type') == 'BreadcrumbList']
        self.assertEqual(crumbs[0]['itemListElement'][-1]['name'], 'LT Accounting Services')
        self.assertEqual(work[0]['name'], 'LT Accounting Services Website')
        self.assertTrue(any(a.get('href') == '/contact' and a.get('data-track-context') == 'work-accounting-practice-website-cta' for a in p.links))
        self.assertTrue(any(a.get('href') == '/work/qualitech' for a in p.links))
        links = [a for a in p.links if a.get('href') == 'https://ltaccountingservices.tax/']
        self.assertEqual(len(links), 1)
        self.assertEqual(links[0].get('target'), '_blank')
        self.assertIn('noopener', links[0].get('rel', ''))
        for name in ['lt-accounting-home-desktop.jpg', 'lt-accounting-home-phone.webp']:
            self.assertIn('/images/work/' + name, html)
            self.assertEqual((ROOT / 'public/images/work' / name).read_bytes(), (ROOT / 'dist/images/work' / name).read_bytes())
        self.assertNotIn('/images/covers/accounting-practice-website', html)
        # Discoverable from /work and the sitemap.
        self.assertTrue(any(a.get('href') == '/work/accounting-practice-website' for a in Page('work').links))
        sitemap = ''.join(f.read_text(encoding='utf-8') for f in (ROOT / 'dist').glob('sitemap-*.xml'))
        self.assertIn('/work/accounting-practice-website/', sitemap)

    def test_automations_excludes_flagged_flows(self):
        p = Page('automations')
        html = raw('automations')
        self.assertNotRegex(html, TEAM_NAMES)
        # #10 Outreach Workflow: no mechanics, providers or listing.
        self.assertNotRegex(html, r'(?i)apollo|hunter\.io|apify|lead enrichment|decision-maker|private doctors')
        # #5 Marketing send emails: not presented as a live customer automation.
        self.assertNotIn('Personalised campaign emails', p.visible)
        self.assertNotRegex(p.visible, r'(?i)sends to the right list|records every send')
        # Remaining catalogue proof is still there.
        for text in ['Quotation follow-up sequence', 'AI-personalised follow-up with human handoff', 'Appointment reminders',
                     'Invoice and payslip parser', 'Chat-to-ticket IT support assistant', 'Automations worth considering']:
            self.assertIn(text, p.visible)
        self.assertIn('13', p.visible)  # featured count tracks the data
        # Qualitech association only where its case page already covers it.
        self.assertEqual([a for a in p.links if a.get('href') == '/work/qualitech'].__len__(), 1)
        # Funnel: existing contact destination, tracked, no new backend.
        contexts = {a.get('data-track-context') for a in p.links if a.get('href') in ('/contact/', '/contact')}
        self.assertEqual(contexts, {'automations-intro', 'automations-cta'})
        self.assertNotRegex(html, r'<form\b')
        self.assertIn('WhatsApp', p.visible)
        self.assertIn('Payment reminders', p.visible)
        self.assertIn('capability examples, not a live-instance status report', p.visible)
        self.assertNotRegex(p.visible, r'(?i)official Meta|ban.safe|zero risk|guaranteed.*safe|Meta.approved')

    def test_preserved_credits_learning_credentials_and_funnel(self):
        for name in ['src/pages/work/sassi.astro', 'src/pages/work/3-stripes-tech.astro',
                     'src/pages/about.astro', 'src/pages/resume.astro', 'src/data/continuing-learning.ts',
                     'src/pages/contact.astro', 'src/layouts/BaseLayout.astro', 'package-lock.json']:
            before = subprocess.check_output(['git', 'show', 'c3d90b66142f6be7069c75adceb1633943261d4b:' + name], cwd=ROOT)
            current = (ROOT / name).read_bytes().replace(bytes([13, 10]), bytes([10]))
            before = before.replace(bytes([13, 10]), bytes([10]))
            if name == 'src/pages/contact.astro':
                # Phase 2 replaces guidance, not form, script or channel configuration.
                for pattern in [rb'<form.*?</form>', rb'<script>.*?</script>', rb'<div class="fallback">.*?</div>']:
                    actual = re.search(pattern, current, re.S)
                    expected = re.search(pattern, before, re.S)
                    assert actual is not None and expected is not None
                    self.assertEqual(actual.group(), expected.group(), name)
                anchors = lambda content: re.findall(rb'<a\b[^>]*(?:calendar.app.google|mailto:|api.whatsapp.com)[^>]*>', content)
                self.assertEqual(anchors(current), anchors(before), name)
            elif name == 'src/pages/work/sassi.astro':
                # Detailed responsibilities and delivered engineering stay untouched.
                start = b'<h2>Responsibilities</h2>'
                end = b'  <!-- DESIGN CONTRIBUTOR -->'
                self.assertEqual(current[current.index(start):current.index(end)], before[before.index(start):before.index(end)], name)
            elif name == 'src/pages/work/3-stripes-tech.astro':
                self.assertEqual(current.split(b'---')[1], before.split(b'---')[1], name)
                for start, end in [(b'  <!-- TEAM -->', b'  <!-- MAIN CONTENT -->'), (b'  <!-- MAIN CONTENT -->', b'  <!-- CTA -->')]:
                    self.assertEqual(current[current.index(start):current.index(end)], before[before.index(start):before.index(end)], name)
            else:
                self.assertEqual(current, before, name)
        for route in ['work/sassi', 'work/3-stripes-tech']:
            self.assertIn('Naeem', Page(route).visible)
            self.assertIn('Rakib', Page(route).visible)
        for title in ['AI Agents Explained: Tools, Limits, and Human Approval', 'AI Beyond Text: Images, Audio, and Video']:
            self.assertIn(title, Page('about').visible)

    def test_no_em_dashes_in_changed_pages(self):
        for route in ['work/qualitech', 'work/accounting-practice-website', 'automations']:
            self.assertNotIn('\u2014', Page(route).visible)

    def test_cv_bytes_unchanged(self):
        for root in ['public', 'dist']:
            for name in ['Antonio-Cumberbatch-CV-2026.pdf', 'resume.pdf']:
                self.assertEqual(hashlib.sha256((ROOT / root / name).read_bytes()).hexdigest(),
                                 'a7afbd123e6edca84bcdef7d902e44f91432ef40779e7e7496c36fb4b06da1a4')


if __name__ == '__main__':
    unittest.main()
