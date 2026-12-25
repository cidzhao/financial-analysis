"""Archive official McDonald's quarterly earnings releases without external dependencies.

Run with the workspace's Python 3 (BeautifulSoup is used for table extraction).
The raw HTML files are preserved byte-for-byte. No missing metric becomes zero.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin, urlsplit
import subprocess
import hashlib
import json
import re
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent
REPORTS = ROOT / 'reports'
REPORTS.mkdir(exist_ok=True)
BASE = 'https://mcdonalds.mediaroom.com/'

def fetch(url):
    return subprocess.check_output(['curl', '--fail', '--silent', '--show-error',
        '--location', '--retry', '2', '--max-time', '45', url])

def archive(year):
    raw = fetch(f'{BASE}index.php?s=2429&year={year}')
    soup = BeautifulSoup(raw, 'html.parser')
    return [(a.get_text(' ', strip=True), urljoin(BASE, a['href']))
            for a in soup.select('a[href]') if 'REPORTS' in a.get_text().upper()
            and 'RESULTS' in a.get_text().upper()]

# Q3 2026 MediaRoom returned HTTP 403; the official Exhibit 99.1 was archived from SEC.
SEC_RELEASES = {
    '2026-Q3': 'https://www.sec.gov/Archives/edgar/data/63908/000006390826000080/exhibit991-9302026.htm',
}
KNOWN_RELEASES = {
    '2023-Q3': 'https://mcdonalds.mediaroom.com/2023-10-30-McDONALDS-REPORTS-THIRD-QUARTER-2023-RESULTS',
    '2023-Q4': 'https://mcdonalds.mediaroom.com/2024-02-05-McDONALDS-REPORTS-FOURTH-QUARTER-AND-FULL-YEAR-2023-RESULTS',
    '2024-Q1': 'https://mcdonalds.mediaroom.com/2024-04-30-McDONALDS-REPORTS-FIRST-QUARTER-2024-RESULTS',
    '2024-Q2': 'https://mcdonalds.mediaroom.com/2024-07-29-McDONALDS-REPORTS-SECOND-QUARTER-2024-RESULTS',
    '2024-Q3': 'https://mcdonalds.mediaroom.com/2024-10-29-McDONALDS-REPORTS-THIRD-QUARTER-2024-RESULTS',
    '2024-Q4': 'https://mcdonalds.mediaroom.com/2025-02-10-McDONALDS-REPORTS-FOURTH-QUARTER-AND-FULL-YEAR-2024-RESULTS',
    '2025-Q1': 'https://mcdonalds.mediaroom.com/2025-05-01-McDONALDS-REPORTS-FIRST-QUARTER-2025-RESULTS',
    '2025-Q2': 'https://mcdonalds.mediaroom.com/2025-08-06-McDONALDS-REPORTS-SECOND-QUARTER-2025-RESULTS',
    '2025-Q3': 'https://mcdonalds.mediaroom.com/2025-11-05-McDONALDS-REPORTS-THIRD-QUARTER-2025-RESULTS',
    '2025-Q4': 'https://mcdonalds.mediaroom.com/2026-02-11-McDONALDS-REPORTS-FOURTH-QUARTER-AND-FULL-YEAR-2025-RESULTS',
    '2026-Q1': 'https://mcdonalds.mediaroom.com/2026-05-07-McDONALDS-REPORTS-FIRST-QUARTER-2026-RESULTS',
    '2026-Q2': 'https://mcdonalds.mediaroom.com/2026-08-04-McDONALDS-REPORTS-SECOND-QUARTER-2026-RESULTS',
    **SEC_RELEASES,
}
links = {}
try:
    for result in ThreadPoolExecutor(max_workers=3).map(archive, [2023, 2024, 2025, 2026]):
        for title, url in result:
            title = title.upper()
            match = re.search(r'(FIRST|SECOND|THIRD|FOURTH) QUARTER(?: AND FULL YEAR)? (20\d\d)', title)
            if not match:
                continue
            quarter = ['FIRST','SECOND','THIRD','FOURTH'].index(match[1]) + 1
            key = f'{match[2]}-Q{quarter}'
            if '2023-Q3' <= key <= '2026-Q3':
                links[key] = url.split('?')[0]
except Exception as exc:
    print('MediaRoom archive unavailable:', exc)
expected = [f'{y}-Q{q}' for y in range(2023, 2027) for q in range(1,5)
            if '2023-Q3' <= f'{y}-Q{q}' <= '2026-Q3']
for key in expected:
    local = REPORTS / f'MCD-{key}-earnings-release.html'
    if key not in links and local.exists():
        links[key] = KNOWN_RELEASES.get(key, f'local:{local.name}')
    elif key in SEC_RELEASES and (REPORTS / f'MCD-{key}-earnings-release.html').exists():
        links[key] = SEC_RELEASES[key]
assert sorted(links) == expected, {'missing': sorted(set(expected)-set(links)), 'found': links}

def download(item):
    key, url = item
    filename = f'MCD-{key}-earnings-release.html'
    path = REPORTS / filename
    raw = path.read_bytes() if path.exists() else fetch(url)
    soup = BeautifulSoup(raw, 'html.parser')
    assert 'REPORTS' in soup.get_text() and len(soup.select('table')) >= 3, (key, url)
    path.write_bytes(raw)
    # A machine-readable copy makes extraction inspectable without altering originals.
    tables = [[[c.get_text(' ',strip=True) for c in row.find_all(['td','th'], recursive=False)]
               for row in table.find_all('tr')]
              for table in soup.select('table')]
    return {'quarter':key, 'source_url':url, 'local_file':'reports/'+filename,
            'document_type':'Official quarterly earnings release (HTML)',
            'bytes':len(raw), 'sha256':hashlib.sha256(raw).hexdigest(), 'tables':tables}

records = sorted(ThreadPoolExecutor(max_workers=3).map(download, sorted(links.items())),
                 key=lambda r:r['quarter'])
(ROOT / 'extracted_tables.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
manifest = {'company':"McDonald's Corporation", 'ticker':'NYSE:MCD',
    'as_of':'2026-12-25', 'coverage':'2023 Q3–2026 Q3',
    'scope':'Latest 13 disclosed quarters; Q4 releases also include full-year statements.',
    'reports':[{k:v for k,v in row.items() if k!='tables'} for row in records]}
(ROOT / 'sources_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
for row in records:
    print(row['quarter'], row['bytes'], row['source_url'])
    for n,t in enumerate(row['tables']):
        nonempty = [r for r in t if any(r)]
        print('  table',n,'rows',len(t),str(nonempty[:2])[:220])
