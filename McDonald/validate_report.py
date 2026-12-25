"""Validate archive integrity, financial reconciliations, links and PDF structure."""
from pathlib import Path
from bs4 import BeautifulSoup
from pypdf import PdfReader
import hashlib,json

ROOT=Path(__file__).resolve().parent
manifest=json.loads((ROOT/'sources_manifest.json').read_text())
data=json.loads((ROOT/'financial_data.json').read_text())
assert len(data['quarters'])==13
assert len({r['quarter'] for r in data['quarters']})==13
files=manifest['reports']+[v for r in manifest['filings'] for v in r['files']]
assert len(files)==39
pdf_pages={}
for f in files:
    p=ROOT/f['local_file']; raw=p.read_bytes()
    assert len(raw)==f['bytes'],p
    assert hashlib.sha256(raw).hexdigest()==f['sha256'],p
    if p.suffix=='.pdf':
        reader=PdfReader(p)
        assert len(reader.pages)>20,p
        assert all(page.mediabox.width>0 and page.mediabox.height>0 for page in reader.pages),p
        pdf_pages[p.name]=len(reader.pages)
    else:
        soup=BeautifulSoup(raw,'html.parser')
        assert len(soup.select('table'))>=3,p

quarters=data['quarters']
for r in quarters:
    for k in ['revenue','net_income','operating_income','cfo','capex','da','assets','equity','debt','global_comps','us_comps']:
        assert r.get(k) is not None,(r['quarter'],k)
    # Primary balance-sheet components should reconcile to the published asset total.
    soup=BeautifulSoup((ROOT/r['filing_file']).read_bytes(),'html.parser')
    table=next(t for t in soup.select('table') if t.find('ix:nonfraction',{'name':'us-gaap:Assets'}) and t.find('ix:nonfraction',{'name':'us-gaap:StockholdersEquity'}))
    other=next(tr for tr in table.select('tr') if tr.get_text(' ',strip=True).lower().startswith('total other assets'))
    def number(s):
        s=s.replace(",", "").replace("$", "").replace(" ", "").strip()
        try: return -float(s[1:-1]) if s.startswith("(") else float(s)
        except ValueError: return None
    vals=[number(c.get_text(' ',strip=True)) for c in other.find_all(['td','th'],recursive=False)[1:]]
    other_value=next(v for v in vals if v is not None)
    assert abs(r['current_assets']+r['ppe']+r['rou_assets']+other_value-r['assets'])<=1.1,r['quarter']
    assert r['fcf']==r['cfo']-r['capex']
    assert r['ebitda']==r['operating_income']+r['da']
    assert r['equity']<0 and r['debt_equity'] is None

for year,revenue,ni,cfo,capex in [(2024,25920,8223,9447,2775),(2025,26885,8563,10551,3365)]:
    rs=[r for r in quarters if r['quarter'].startswith(str(year))]
    for key,expected in [('revenue',revenue),('net_income',ni),('cfo',cfo),('capex',capex)]:
        assert abs(sum(r[key] for r in rs)-expected)<=1.1,(year,key)
assert quarters[-1]['quarter']=='2026-Q3'
assert quarters[-1]['revenue']==7157 and quarters[-1]['operating_income']==3595 and quarters[-1]['net_income']==2486
assert quarters[-1]['cfo']==3031 and quarters[-1]['da']==567
assert abs(sum(r['fcf'] for r in quarters[-4:]) - sum(r['cfo']-r['capex'] for r in quarters[-4:]))<1e-6
assert all(c['pass'] for c in data['checks'])
html=BeautifulSoup((ROOT/'mcdonald_financial_analysis.html').read_text(),'html.parser')
assert not html.select('script[src]') and not html.select('link[rel=stylesheet]')
embedded=json.loads(html.find('script',id='financial-data').string)
assert embedded==data
result={'status':'passed','files_verified':len(files),'quarters':len(quarters),
 'pdf_pages':pdf_pages,'income_reconciliations':len(data['checks']),
 'annual_reconciliations':'2024 and 2025 income and cash flows passed',
 'source_archive_sha256':'passed','all_quarter_balance_sheet_components':'passed',
 'embedded_snapshot_matches_json':True,'report_has_no_external_runtime_dependencies':True}
(ROOT/'validation_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
print(json.dumps(result,ensure_ascii=False,indent=2))
