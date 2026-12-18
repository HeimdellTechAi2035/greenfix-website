"""Align deployed GreenFix HTML with approved contact and canonical data."""
from pathlib import Path
import re
import json
import sys

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1])
OLD = ' &middot; Andrew direct: <a href="tel:+447447804597">07447 804597</a>'
MAP = 'https://www.google.com/maps?cid=7185723301089874500'
COMPANY = 'https://find-and-update.company-information.service.gov.uk/company/17241761'
old_phone = re.compile(r'(?:\+44\s*|0044\s*|0)7447[\s-]*804597')
count = 0
for path in ROOT.rglob('*.html'):
    if any(part in {'.git', '_site', 'node_modules'} for part in path.relative_to(ROOT).parts):
        continue
    original = path.read_text(encoding='utf-8')
    updated = original.replace(OLD, '')
    updated = re.sub(r'(https://greenfixexterior-care\.co\.uk/blog)(?=["<\s])', r'\1/', updated)
    updated = updated.replace('href="/blog"', 'href="/blog/"')
    updated = re.sub(r'("' + re.escape(COMPANY) + r'")(?=\s*\])', r'\1,' + '\n    "' + MAP + '"', updated)
    if old_phone.search(updated):
        raise SystemExit(f'Unexpected obsolete number in {path}; deployment stopped')
    if updated != original:
        path.write_text(updated, encoding='utf-8')
        count += 1
print(f'AI visibility normalization: {count} HTML files updated; obsolete phone check passed.')
