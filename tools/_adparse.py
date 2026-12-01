# helper for build_ads_library.py: pull primary text / headline from the ad caption markdown files
import re


def parse_sections(path):
    t = open(path, encoding='utf-8').read().replace('\r\n', '\n')
    parts = re.split(r'(?m)^(?=#{2,4} (?:Ad )?\d+[a-d]?\b)', t)
    out = {}
    for p in parts:
        m = re.match(r'#{2,4} (?:Ad )?(\d+[a-d]?)\b[^\n]*', p)
        if not m:
            continue
        aid = m.group(1)
        d = {}
        pm = re.search(r'\*\*Primary text\*\*\s*\n(.*?)(?=\n\*\*|\n---|\n#{2,4} |\Z)', p, re.S)
        if pm:
            d['primary'] = pm.group(1).strip()
        else:
            body = p.split('\n', 1)[1] if '\n' in p else ''
            body = re.sub(r'(?m)^(Poster|\(Meta rule)[^\n]*\n', '', body)
            body = re.sub(r'(?m)^Primary text:\s*\n', '', body)
            body = re.split(r'(?m)^(?:Headlines?|Card headlines)[:\s*]', body)[0]
            body = body.split('\n---')[0].strip()
            if len(body) > 40:
                d['primary'] = body
        hm = re.search(r'\*\*Headline:?\*\*:?\s*(.+)', p)
        if hm:
            d['headline'] = hm.group(1).strip()
        else:
            hm = re.search(r'\*\*Headlines[^\n]*\n\s*1\.\s*(.+)', p)
            if not hm:
                hm = re.search(r'(?m)^Headlines: 1\. (.+?)(?: [^ -~] 2\.|$)', p)
            if hm:
                d['headline'] = hm.group(1).strip()
        dm = re.search(r'\*\*Description:?\*\*:?\s*(.+)', p)
        if dm:
            d['description'] = dm.group(1).strip()
        lm = re.search(r'\*\*Link:\*\*\s*(\S+)', p)
        if lm:
            d['link'] = lm.group(1).strip()
        if d and aid not in out:
            out[aid] = d
    return out
