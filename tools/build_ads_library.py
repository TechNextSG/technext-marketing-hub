#!/usr/bin/env python3
"""Build the TechNext Ads Library data + images.

Run:  python tools/build_ads_library.py
Reads the Facebook ad posters + caption files from the shared Drive, writes
  assets/ads/library/thumb/*.jpg   (640 px wide, q80)
  assets/ads/library/full/*.jpg    (1600 px wide, q85)
  assets/ads/library/ads-library-data.js   (window.ADS_LIB, ASCII only)
  ads-change-log.html              (ASCII copy of the paid-ads change log)

NOTE: assets/ads/ads.js belongs to the Paid Ads Studio (paid-ads.html), so the
library keeps its own folder assets/ads/library/ and does not touch it.

Status/history come from the change log + project notes (latest note wins).
Statuses are "as of" ASOF below. No spend, cost or lead numbers are written.
"""
import csv
import json
import os
import re
import sys

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _adparse import parse_sections  # noqa: E402

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, 'assets', 'ads', 'library')
ASOF = '1 Dec 2026'

SOCIAL = r'G:\Shared drives\Marketing\02. TechNext Folder\02. TechNext Social Media Posting Image'
FB = os.path.join(SOCIAL, r'00. All Images (2026-10-09 to 10-10)\Facebook Ads (Oct-Dec)')
ANGLE = os.path.join(SOCIAL, r'33. BIR CAS Angle Test Ads (2026-11-30)')
GADS = r'G:\Shared drives\Marketing\02. TechNext Folder\09. TechNext Google Ads (Oct-Nov 2026)'

BOOK_SHORT = 'technext.odoo.com/book/c82cf8a9'
BOOK_FULL = 'technext.odoo.com/appointment/secure-your-bir-compliance-blueprint-15-min-call-2'

C_URGENCY = 'BIR Urgency - Leads - Dec 31 (Nov 2026)'
C_CPA = 'BIR CAS - CPA Overhaul - Leads (Ads 265-267, Nov 2026)'
C_5D = 'BIR CAS - 5 Days Set-Up - Leads PH (Ads 275-278, Dec 2026)'
C_TEST = 'BIR CAS - Angle Test - Leads PH (Ads 279-281, Dec 2026)'
C_XP = '5-Day Express - BIR CAS - Leads (9 to 23 Nov)'
C_TRAFFIC = 'BIR traffic campaigns (one per ad)'
C_NONE = 'Not in Meta (drafted only)'

BC, EI, FD, DL = 'BIR CAS', 'E-invoicing', '5 Days*', 'Deadline'


def md(name):
    return parse_sections(os.path.join(FB, name))


S_START = md('233-235-246-247-technext-fb-ads-5-day-start-instantly-captions.md')
S_EXP = md('242-244-technext-fb-ads-5-day-express-captions.md')
S_REV = md('248-255-technext-fb-ads-revision-2026-11-12-copy-and-retargeting.md')
S_BB = md('233b-235b-technext-fb-ads-revision-2026-11-12-captions.md')
S_SET = md('275-278-technext-fb-ads-5-days-bir-cas-set-up-copy.md')
S_TEST = parse_sections(os.path.join(ANGLE, '279-281-technext-fb-ads-angle-test-captions.md'))


def calm():
    t = open(os.path.join(FB, '279-283-technext-fb-ads-calm-january-copy.md'), encoding='utf-8').read()
    out = {}
    for blk in re.split(r'(?m)^## Ad ', t)[1:]:
        n = blk[:3]
        g = lambda k: (re.search(r'- \*\*%s:\*\*\s*(.+)' % k, blk) or [None, ''])[1].strip()
        out[n] = dict(primary=g('Primary text'), headline=g('Headline'), description=g('Description'),
                      button=g('Button'), link=g('Link'))
    return out


S_CALM = calm()


def cj_landing(link):
    if link.startswith('NEEDS'):
        return 'Gated checklist page (not built)'
    return re.sub(r'\s*\(.*$', '', strip_utm(link)) or 'technext.asia'


def test_caption(n):
    t = open(os.path.join(ANGLE, '279-281-technext-fb-ads-angle-test-captions.md'), encoding='utf-8').read()
    blk = [b for b in re.split(r'(?m)^## Ad ', t) if b.startswith(n)][0]
    cap = re.search(r'\*\*Caption\*\*\s*\n(.*?)\n\*\*Headline', blk, re.S).group(1)
    lines = [l for l in cap.strip().split('\n') if 'technext.odoo.com' not in l and not l.startswith('#')]
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(lines)).strip()


def strip_utm(u):
    u = re.sub(r'^https?://', '', u or '')
    return u.split('?utm_')[0].split('?')[0] if '?utm' in u else u


# ---- hand-set copy that is newer than the caption files (comparison page, 26 Nov / 1 Dec) ----
P233 = ("\u26a0\ufe0f BIR EIS (E-INVOICING) DEADLINE: 31 DEC 2026!\n"
        "From 31 December 2026, BIR CAS and CBA users must issue e-invoices. Your Permit to Issue (PTI) comes first, so don't leave it to the last week.\n"
        "Keep your current software. Our BIR Compliance Experts set up your BIR CAS, including its books, 2307, SLSP and SAWT. As quick as 5 days.*\n"
        "Day 1 this week. Days 2 to 5 are revealed in your 15 to 20 minute online meeting.\n"
        "Secure your BIR Compliance Blueprint \U0001F449\n"
        "*Timing depends on your scope and data. 31 Dec 2026: CAS/CBA users issue e-invoices (RR 11-2025 as amended by RR 26-2025, RMC 98-2026); micro taxpayers are exempt. Your accountant or RDO confirms what applies to you. TechNext is not affiliated with the BIR.")
P267 = ("\u26a0\ufe0f BIR EIS (E-INVOICING) DEADLINE: 31 DEC 2026!\n"
        "From 31 December 2026, BIR CAS and CBA users must issue e-invoices.\n"
        "If the RDO issued a Letter of Authority (LOA) today, could your system show every posted entry locked and every change logged?\n"
        "We set up locked periods, a full audit log of every edit and SLSP matched to the general ledger, beside your current software.\n"
        "Secure your BIR Compliance Blueprint in a 15 minute online meeting \U0001F449\n"
        "31 Dec 2026: CAS/CBA users issue e-invoices (RR 11-2025 as amended by RR 26-2025, RMC 98-2026); micro taxpayers are exempt. Your accountant or RDO confirms what applies to you. TechNext is not affiliated with the BIR.")
P266 = ("CPA firms: your clients' 2026 BIR CAS books go to ORUS by 30 Jan 2027. Covered CAS and CBA users must also issue e-invoices from 31 Dec 2026.\n"
        "File a BIR return late and it costs a 25% surcharge plus 12% interest a year (10% and 6% for micro and small taxpayers). Last cycle the books deadline moved because ORUS struggled. Don't plan on that twice. December is year end close.\n"
        "Partner with TechNext. We set up the system side across your client portfolio: CAS books, sample outputs, branch invoice series and audit trails. Your firm keeps the tax advisory and the client. Your client files at its own RDO.\n"
        "Book a 15 minute partner meeting this week.\n"
        "TechNext is not affiliated with the BIR. Confirm coverage and dates with your RDO.")


def f(name, folder=FB):
    p = os.path.join(folder, name)
    if not os.path.exists(p):
        raise SystemExit('missing poster: ' + p)
    return p


def gtxt(sec, aid, key, default=''):
    return (sec.get(aid) or {}).get(key, default)


ADS = []


def ad(**k):
    ADS.append(k)


# ------------------------------------------------------------------ LIVE
for n, title, angles, cap, hl, ds in [
    ('281', 'Deadline', [DL, EI, BC, FD], '281', None, None),
    ('280', 'SAP, QuickBooks or Excel users', [EI, DL, BC, FD], '280', None, None),
    ('279', 'Business owners', [BC, FD, DL, EI], '279', None, None),
]:
    fn = {'279': '279-technext-bir-cas-owner-paper-storm-ad-4x5.png',
          '280': '280-technext-bir-cas-sap-einvoicing-deadline-ad-4x5.png',
          '281': '281-technext-bir-cas-deadline-flying-pages-ad-4x5.png'}[n]
    ad(id=n, label='Ad %s' % n, group='BIR CAS Angle Test: ' + title, sort='2026-12-01.%s' % n, status='live',
       angles=angles, headline=gtxt(S_TEST, n, 'headline'), description=gtxt(S_TEST, n, 'description'),
       primary=test_caption(n),
       cta='Book now', landing=BOOK_SHORT, campaign=C_TEST, start='1 Dec 2026', end='16 Dec 2026 (00:00)',
       images=[f(fn, os.path.join(ANGLE, 'Ad 4x5'))],
       note='Launched 1 Dec 2026, in Meta review at launch. Runs as the TechNext Page post with a Book now button.')

# ------------------------------------------------------------------ PAUSED
for n, title, fn, ang in [
    ('278', 'Our BIR experts handle your CAS (stopwatch)', '278-technext-fb-ad-5-days-bir-cas-set-up-stopwatch-poster385.png', [BC, FD]),
    ('277', 'BIR EIS, invoice booklet to e-invoice', '277-technext-fb-ad-5-days-bir-eis-set-up-booklet-to-screen.png', [EI, FD]),
    ('276', 'BIR EIS, every invoice checked', '276-technext-fb-ad-5-days-bir-eis-set-up-magnifier-check.png', [EI, FD]),
    ('275', 'BIR CAS, start this week', '275-technext-fb-ad-5-days-bir-cas-set-up-start-button-poster382.png', [BC, FD]),
]:
    ad(id=n, label='Ad %s' % n, group='5 Days* Set-Up: ' + title, sort='2026-11-24.%s' % n, status='paused', angles=ang,
       headline=gtxt(S_SET, n, 'headline'), description=gtxt(S_SET, n, 'description'), primary=gtxt(S_SET, n, 'primary'),
       cta='Book now', landing=BOOK_FULL, campaign=C_5D, start='24 Nov 2026', end='31 Dec 2026 (planned)',
       images=[f(fn)], note='Campaign switched off 25 Nov 2026 ("postpone all Facebook ads") and not switched back on.')

# ------------------------------------------------------------------ DRAFT - Calm January (never published)
CJ = [('283', 'The January List (lead magnet)', '283-technext-fb-ad-calm-january-january-list-checklist.png', [BC, DL]),
      ('282', 'One ledger, all BIR CAS books', '282-technext-fb-ad-calm-january-one-ledger-all-books.png', [BC, FD]),
      ('281', '30 Jan ORUS books', '281-technext-fb-ad-calm-january-30-jan-orus-books.png', [BC, DL]),
      ('280', 'Spreadsheets to BIR CAS books', '280-technext-fb-ad-calm-january-spreadsheet-to-books.png', [BC, FD]),
      ('279', 'Holiday slots (retarget)', '279-technext-fb-ad-calm-january-holiday-slots.png', [BC, FD])]
for n, title, fn, ang in CJ:
    d = S_CALM[n]
    ad(id='CJ-' + n, label='Ad %s (Calm January)' % n, group='Calm January: ' + title, sort='2026-11-24.c%s' % n,
       status='draft', angles=ang, headline=d['headline'], description=d['description'], primary=d['primary'],
       cta=d['button'] or 'Book now', landing=cj_landing(d['link']), campaign=C_NONE,
       start='Not started', end='-', images=[f(fn)],
       note='Posters and copy only. Never put in Meta. Same ad numbers 279 to 281 were later used for the Angle Test ads above.')

# ------------------------------------------------------------------ DRAFT - Ad 266 v4
ad(id='266', label='Ad 266 (v4 draft)', group='CPA firms: BIR CAS books due 30 Jan', sort='2026-11-25.266', status='draft',
   angles=[BC, DL], headline="BIR CAS Due 30 Jan 2027. Don't File Late", description='Book a 15 min partner meeting',
   primary=P266, cta='Book now', landing='technext.asia/bir-firm-deadlines', campaign=C_CPA,
   start='13 Nov 2026 (original v2 ad)', end='Off since 24 Nov 2026',
   images=[f('266-technext-fb-ad-bir-cas-books-due-30-jan-v4.png'), f('266-technext-fb-ad-bir-cas-books-due-30-jan-v4-1x1.png')],
   note='The original Ad 266 ran 13 to 24 Nov and is off. This v4 poster and copy was never published (Meta refused the portrait image for in-stream). Check in Ads Manager.')

# ------------------------------------------------------------------ LIVE - 267, 233 (older)
ad(id='267', label='Ad 267', group='CPA Overhaul: Audit-Proof', sort='2026-11-13.267', status='live', angles=[EI, DL, BC],
   headline='BIR EIS (E-Invoicing) Deadline: 31 Dec 2026. Is Your System Audit-Proof?',
   description='E-invoices from 31 Dec 2026. 15 min online meeting.', primary=P267, cta='Book now', landing=BOOK_FULL,
   campaign=C_CPA, start='13 Nov 2026', end='17 Dec 2026 (23:59)',
   images=[f('267-technext-fb-ad-bir-eis-deadline-31-dec-blueprint.png')],
   note='Poster and copy updated in place 25 and 26 Nov. Landing page changed to the booking page on 1 Dec. Runs as the existing Page post.')

# ------------------------------------------------------------------ DRAFT - 248-255 + 233b/235b
REV = [('255', 'This week\'s slots are open', '255-technext-fb-ad-5-day-bir-cas-slots-open.png', [BC, FD]),
       ('254', 'Proof carousel (4 cards)', None, [BC, FD]),
       ('253', 'Four questions answered', '253-technext-fb-ad-5-day-bir-cas-4-questions.png', [BC, FD]),
       ('252', 'Keep your software', '252-technext-fb-ad-keep-your-software-5-day-bir-cas.png', [BC, FD]),
       ('251', 'Your BIR CAS blueprint', '251-technext-fb-ad-5-day-bir-cas-blueprint.png', [BC, FD]),
       ('250', 'ORUS date 30 Jan 2027', '250-technext-fb-ad-orus-30-jan-5-day-bir-cas-start.png', [BC, FD, DL]),
       ('249', 'Still doing 2307 by hand?', '249-technext-fb-ad-2307-by-hand-5-day-bir-cas-setup.png', [BC, FD]),
       ('248', 'For accountants', '248-technext-fb-ad-for-accountants-5-day-bir-cas-setup.png', [BC, FD])]
for n, title, fn, ang in REV:
    if n == '254':
        imgs = [f('254%s-technext-fb-ad-carousel-%s.png' % (c, s)) for c, s in
                [('a', '1-142-projects'), ('b', '2-clients-countries'), ('c', '3-experts'), ('d', '4-pick-a-slot')]]
    else:
        imgs = [f(fn)]
    ad(id=n, label='Ad %s' % n, group='Revision set: ' + title, sort='2026-11-12.%s' % n, status='draft', angles=ang,
       headline=gtxt(S_REV, n, 'headline') or '142 Projects. BIR CAS Next. (card 1 of 4)', description='', primary=gtxt(S_REV, n, 'primary'), cta='Book now',
       landing='Same as the live ads (not set)', campaign=C_NONE, start='Not started', end='-', images=imgs,
       note='Prepared 12 Nov 2026 as posters and copy only. Not put in Meta. Older copy (mentions 30 Jan 2027 / ORUS).')
for n, title, fn in [('235', 'BIR CAS taking months? (hook B)', '235b-technext-fb-ad-bir-cas-setup-taking-months.png'),
                     ('233', 'BIR CAS on your list? (hook A)', '233b-technext-fb-ad-bir-cas-on-your-list.png')]:
    ad(id=n + 'b', label='Ad %sb' % n, group='Revision: ' + title, sort='2026-11-12.%sb' % n, status='draft', angles=[BC, FD],
       headline=gtxt(S_BB, n + 'b', 'headline'), description='', primary=gtxt(S_BB, n + 'b', 'primary'), cta='Book now',
       landing='Same as live ads 233 and 235', campaign=C_NONE, start='Not started', end='-', images=[f(fn)],
       note='Prepared 12 Nov 2026 as new versions of ads 233 and 235. Not put in Meta. Older copy (mentions 30 Jan 2027 / ORUS).')

# ------------------------------------------------------------------ ENDED + paused older
for n, fn, ang in [('247', '247-technext-fb-ad-5-day-start-instantly-experts.png', [BC, FD]),
                   ('246', '246-technext-fb-ad-5-day-start-instantly-site-hero.png', [BC, FD])]:
    ad(id=n, label='Ad %s' % n, group='5-Day Express campaign', sort='2026-11-09.%s' % n, status='ended', angles=ang,
       headline=gtxt(S_START, n, 'headline'), description=gtxt(S_START, n, 'description'), primary=gtxt(S_START, n, 'primary'),
       cta='Book now', landing=BOOK_SHORT, campaign=C_XP, start='9 Nov 2026', end='24 Nov 2026 (scheduled end)',
       images=[f(fn)], note='Poster and copy replaced on 11 Nov 2026 (this is the 10 Nov wording). Ads switched off after the campaign ended. Retired.')
for n, fn, ang in [('244', '244-technext-fb-ad-5-day-express-books-and-forms.png', [BC, FD]),
                   ('243', '243-technext-fb-ad-5-day-express-five-days.png', [BC, FD]),
                   ('242', '242-technext-fb-ad-5-day-express-deadline.png', [BC, FD, DL])]:
    ad(id=n, label='Ad %s' % n, group='Traffic ads (5-Day Express)', sort='2026-11-09.%s' % n, status='paused', angles=ang,
       headline=gtxt(S_EXP, n, 'headline'), description=gtxt(S_EXP, n, 'description'), primary=gtxt(S_EXP, n, 'primary'),
       cta='Book now', landing='technext.asia/bir-adviser-call#book', campaign=C_TRAFFIC, start='9 Nov 2026',
       end='Paused (off)', images=[f(fn)],
       note='Traffic campaigns were switched off in Nov and were off at the 25 Nov all-campaign check. Older copy (mentions Odoo and NextSprint). Confirm in Ads Manager.')
ad(id='235', label='Ad 235', group='5-Day Express: Advisers', sort='2026-10-29.235', status='paused', angles=[BC, FD],
   headline=gtxt(S_START, '235', 'headline'), description=gtxt(S_START, '235', 'description'), primary=gtxt(S_START, '235', 'primary'),
   cta='Book now', landing=BOOK_FULL, campaign=C_URGENCY, start='29 Oct 2026', end='Off since 25 Nov 2026',
   images=[f('235-technext-fb-ad-5-day-start-instantly-experts.png')],
   note='Switched off 25 Nov 2026 ("focus on 233"). Ad 233 in the same campaign stays on.')
ad(id='233', label='Ad 233', group='5-Day Express: Sprint board', sort='2026-10-29.233', status='live', angles=[EI, DL, FD, BC],
   headline='BIR EIS (E-Invoicing) Deadline: 31 Dec 2026!', description='Secure your BIR Blueprint. 15 min online meeting.',
   primary=P233, cta='Book now', landing=BOOK_FULL, campaign=C_URGENCY, start='29 Oct 2026', end='17 Dec 2026 (23:59)',
   images=[f('233-technext-fb-ad-bir-eis-deadline-31-dec-blueprint.png')],
   note='Ran 29 Oct to 19 Nov, restarted 25 Nov 2026. Poster and copy updated in place 25 and 26 Nov. Runs as the existing Page post.')

ADS.sort(key=lambda a: a['sort'], reverse=True)


# ------------------------------------------------------------------ images
def make_images():
    for sub in ('thumb', 'full'):
        os.makedirs(os.path.join(OUT, sub), exist_ok=True)
    for a in ADS:
        imgs = []
        for i, src in enumerate(a['images']):
            slug = re.sub(r'[^a-z0-9]+', '-', a['id'].lower()).strip('-') + ('' if len(a['images']) == 1 else '-%d' % (i + 1))
            im = Image.open(src).convert('RGB')
            for sub, w, q in (('thumb', 640, 80), ('full', 1600, 85)):
                h = round(im.height * w / im.width)
                r = im.resize((w, h), Image.LANCZOS)
                r.save(os.path.join(OUT, sub, slug + '.jpg'), 'JPEG', quality=q, optimize=True, progressive=True)
            imgs.append({'thumb': 'assets/ads/library/thumb/%s.jpg' % slug, 'full': 'assets/ads/library/full/%s.jpg' % slug,
                         'file': os.path.basename(src), 'w': 640, 'h': round(im.height * 640 / im.width)})
        a['images'] = imgs
        a['poster'] = imgs[0]['file'] if len(imgs) == 1 else ' + '.join(x['file'] for x in imgs)


# ------------------------------------------------------------------ google ads
def google():
    rows = list(csv.reader(open(os.path.join(GADS, '3-ads.csv'), encoding='utf-8-sig')))
    head = rows[0]
    out = []
    names = {'cas': 'A (original copy)', 'cas-copy-b': 'B (pain-led copy test)', 'cas-system': 'Accounting system'}
    for r in rows[1:]:
        d = dict(zip(head, r))
        hl = [d['Headline %d' % i] for i in range(1, 16) if d.get('Headline %d' % i)]
        ds = [d['Description %d' % i] for i in range(1, 5) if d.get('Description %d' % i)]
        key = re.search(r'utm_content=([\w-]+)', d['Final URL']).group(1)
        out.append(dict(adgroup=d['Ad Group'], ad='Responsive search ad, ' + names.get(key, key), headlines=hl,
                        descriptions=ds, url=strip_utm(d['Final URL']), path='/' + d['Path 1'] + '/' + d['Path 2'],
                        pinned='Headline 1 pinned: ' + hl[0],
                        status='Paused with the campaign (12 Nov 2026)'))
    sl = list(csv.reader(open(os.path.join(GADS, '5-sitelinks.csv'), encoding='utf-8-sig')))[1:]
    co = [r[1] for r in list(csv.reader(open(os.path.join(GADS, '6-callouts.csv'), encoding='utf-8-sig')))[1:]]
    sn = list(csv.reader(open(os.path.join(GADS, '7-structured-snippet.csv'), encoding='utf-8-sig')))[1]
    return dict(
        campaign=dict(name='TN Search - BIR PH - Nov15', type='Search (Google Search network only)',
                      status='Paused', statusNote='Switched on 23 Oct 2026, paused 12 Nov 2026 ("stop Google Ads running"). Nothing is running on Google now.',
                      dates='23 Oct to 15 Nov 2026', place='Philippines, English'),
        ads=out,
        notes=['Copy follows the 9 Nov rule: no Odoo or ERP in any Google ad text. Lead with BIR CAS and the 5 Days* offer. Rewritten again 11 Nov 2026 so every headline names BIR CAS.',
               'The BIR E-Invoicing ad group was paused on 3 Nov 2026 (CAS comes first). The Odoo Philippines ad group was renamed BIR CAS Accounting System.',
               'The other two Google campaigns in the account were already paused or removed.'],
        sitelinks=[dict(title=r[2], l1=r[3], l2=r[4], url=strip_utm(r[5]), level=r[1]) for r in sl],
        callouts=co, snippet=dict(header=sn[1], values=sn[2].split(';')))


# ---- redaction for the public change-log copy: no spend, budget, cost, CPA/CPL, limit, lead/result counts, money ----
MONEY = re.compile(r'(?:about |roughly |max(?:imum)? |around )?(?:US\$|S\$|\$|PHP\s?|₱|\bP(?=\d))\s?\d[\d,]*(?:\.\d+)?(?:\s?[kKmM]\b)?(?:\s?(?:to|-)\s?(?:US\$|S\$|\$|PHP\s?|₱)?\s?\d[\d,]*(?:\.\d+)?(?:\s?[kKmM]\b)?)?(?:\s?(?:/|a |per )(?:day|month|week))?')
COUNT = re.compile(r'\b\d[\d,.]*\s+(?:Meta |CRM |Odoo |real |open |new |form-only |booking )*(?:leads?|results?|bookings?|conversions?|clicks?|link clicks?|impressions?)\b', re.I)
PCT = re.compile(r'\b\d+(?:\.\d+)?%\s+(?:of\s+)?(?:the\s+|ad \d+\'s\s+|its\s+)?(?:spend|budget|leads?|clicks?)\b', re.I)
SENT_KEYS = re.compile(r'spen[dt]|budget|\bCP[ALMC]\b|cost|per lead|spending limit|\bleads?\b.*\d|\d.*\bleads?\b|/day|/month|a day\b|per day|daily|lifetime|\bresults?\b.*\d|ROAS|\bCTR\b', re.I)


def redact_text(s):
    s = MONEY.sub('[internal]', s)
    s = COUNT.sub('[internal]', s)
    s = PCT.sub('[internal]', s)
    parts = re.split(r'(?<=[.;])\s+', s)
    out = []
    for x in parts:
        if SENT_KEYS.search(x) and 'Delivery' not in x[:0]:
            x = '[internal]'
        out.append(x)
    s = ' '.join(out)
    s = re.sub(r'(\[internal\][\s,;.()]*){2,}', '[internal] ', s)
    return s.strip()


def redact_sub(s):
    s = re.sub(r'; Ad 267 and Ad 233 budgets cut 50%:[^;)]*', '; Ad 267 and Ad 233 budgets reduced', s)
    s = re.sub(r', US\$\d+/day to 15 Dec', ', runs to 15 Dec', s)
    s = re.sub(r'\d+ likes', 'its likes', s)
    return MONEY.sub('[internal]', s)


def redact_html(h):
    def td(m):
        inner = m.group(2)
        toks = re.split(r'(<[^>]+>)', inner)
        toks = [x if x.startswith('<') else redact_text(x) for x in toks]
        return m.group(1) + ''.join(toks) + m.group(3)
    h = re.sub(r'(<p class="sub">)(.*?)(</p>)', lambda m: m.group(1) + redact_sub(m.group(2)) + m.group(3), h, flags=re.S)
    head, sep, body = h.partition('<tbody')
    def row(m):
        n = [0]

        def cell(c):
            n[0] += 1
            if n[0] == 3:  # campaign / ad name: keep the name, only strip money
                return c.group(1) + MONEY.sub('[internal]', c.group(2)) + c.group(3)
            return td(c)
        return re.sub(r'(<td[^>]*>)(.*?)(</td>)', cell, m.group(0), flags=re.S)
    body = re.sub(r'<tr .*?</tr>', row, body, flags=re.S)
    return head + sep + body


def changelog():
    src = os.path.join(FB, '00-technext-paid-ads-change-log.html')
    t = open(src, encoding='utf-8').read()
    if 'name="robots"' not in t:
        t = t.replace('<meta charset="utf-8">', '<meta charset="utf-8">\n<meta name="robots" content="noindex,nofollow">', 1)
    t = redact_html(t)
    # non-ASCII -> HTML entities (the page script has no non-ASCII; checked below)
    t = t.encode('ascii', 'xmlcharrefreplace').decode('ascii')
    open(os.path.join(REPO, 'ads-change-log.html'), 'w', encoding='ascii', newline='\n').write(t)
    return len(t)


def main():
    # Owner 1 Dec 2026: show only current active ads
    ADS[:] = [a for a in ADS if a['status'] == 'live']
    make_images()
    data = dict(asof=ASOF, ads=ADS, google=google())
    js = 'window.ADS_LIB=' + json.dumps(data, ensure_ascii=True, indent=1) + ';\n'
    open(os.path.join(OUT, 'ads-library-data.js'), 'w', encoding='ascii', newline='\n').write(js)
    n = changelog()
    from collections import Counter
    print(Counter(a['status'] for a in ADS), len(ADS), 'ads;', 'changelog', n, 'bytes')


if __name__ == '__main__':
    main()
