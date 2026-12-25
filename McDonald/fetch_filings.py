"""Download full SEC filings, retaining canonical provenance and retrieval host."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json, hashlib, subprocess
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parent
# Accession numbers and filing dates checked against SEC filing detail pages.
FILINGS=[
 ('2023-Q3','20230930','000006390823000101','2023-11-02','mcd930202310q.pdf'),
 ('2023-Q4','20231231','000006390824000072','2024-02-22','mcd1231202310k.pdf'),
 ('2024-Q1','20240331','000006390824000092','2024-05-08','10Q03312024.pdf'),
 ('2024-Q2','20240630','000006390824000123','2024-08-08','10Q06302024.pdf'),
 ('2024-Q3','20240930','000006390824000156','2024-11-07','10Q09302024.pdf'),
 ('2024-Q4','20241231','000006390825000012','2025-02-25','mcd1231202410k.pdf'),
 ('2025-Q1','20250331','000006390825000025','2025-05-12','10Q03312025.pdf'),
 ('2025-Q2','20250630','000006390825000039','2025-08-06','10Q06302025.pdf'),
 ('2025-Q3','20250930','000006390825000059','2025-11-05','10Q09302025.pdf'),
 ('2025-Q4','20251231','000006390826000035','2026-02-24','mcd1231202510k.pdf'),
 ('2026-Q1','20260331','000006390826000051','2026-05-07','10Q03312026.pdf'),
 ('2026-Q2','20260630','000006390826000073','2026-08-07','10Q06302026.pdf'),
 ('2026-Q3','20260930','000006390826000083','2026-11-06','10Q09302026.pdf'),
]

def download(item):
    quarter,period,accession,date,pdf=item
    kind='10-K' if quarter.endswith('Q4') else '10-Q'
    canonical=f'https://www.sec.gov/Archives/edgar/data/63908/{accession}/'
    mirror=f'https://d1f19qmytqk9eo.cloudfront.net/edgar0105/{date.replace("-","/")}/63908/{accession}/document/'
    out={'quarter':quarter,'form':kind,'period_end':f'{period[:4]}-{period[4:6]}-{period[6:]}',
         'filing_date':date,'accession':accession,'files':[]}
    for name,extension in [(f'mcd-{period}.htm','html'),(pdf,'pdf')]:
        local=f'reports/MCD-{quarter}-{kind}.{extension}'
        path=ROOT/local
        url=mirror+name
        raw=path.read_bytes() if path.exists() else subprocess.check_output([
            'curl','--fail','--silent','--show-error','--location','--retry','2','--max-time','45',url])
        if extension=='pdf':
            assert raw.startswith(b'%PDF-'),(quarter,'not a PDF')
        else:
            soup=BeautifulSoup(raw,'html.parser')
            assert soup.title and period in soup.title.get_text(), (quarter,'wrong document')
            assert len(soup.select('table'))>20,(quarter,'incomplete filing')
        path.write_bytes(raw)
        out['files'].append({'local_file':local,'source_url':canonical+name,'download_url':url,
            'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()})
    print(quarter,kind,'HTML + PDF downloaded',flush=True)
    return out

if __name__=='__main__':
    with ThreadPoolExecutor(max_workers=3) as pool:
        rows=sorted(pool.map(download,FILINGS),key=lambda r:r['quarter'])
    p=ROOT/'sources_manifest.json'
    manifest=json.loads(p.read_text())
    manifest['filings']=rows
    manifest['retrieval_note']='SEC and corporate PDF hosts returned HTTP 403 to direct downloads. Official releases were downloaded from McDonald’s MediaRoom; full SEC documents were retrieved from a public EDGAR mirror, with canonical SEC URLs, accession IDs and SHA-256 checksums retained.'
    p.write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
