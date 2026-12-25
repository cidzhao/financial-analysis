"""Build reviewed quarterly data from archived releases and inline XBRL filings.

All monetary values are USD millions internally, shares are millions, EPS is USD.
Q4 cash flows and D&A = full year minus nine months. Missing stays None.
"""
from pathlib import Path
from bs4 import BeautifulSoup
from datetime import date
import json,re

ROOT=Path(__file__).resolve().parent
manifest=json.loads((ROOT/'sources_manifest.json').read_text())
releases={r['quarter']:r for r in json.loads((ROOT/'extracted_tables.json').read_text())}

def number(s):
    s=s.replace('\xa0','').replace(',','').replace('$','').replace('%','').replace(' ','').strip()
    if s in ['—','–','-']:return 0.0 # explicitly reported dash, not a missing cell
    if not s:return None
    try:return -float(s[1:-1]) if s.startswith('(') and s.endswith(')') else float(s)
    except ValueError:return None

def row_value(table,label,index=0):
    for row in table:
        if row and re.sub(r'\s+',' ',row[0]).strip().casefold()==label.casefold():
            vals=[v for v in (number(c) for c in row[1:]) if v is not None]
            return vals[index] if len(vals)>index else None
    return None

class Filing:
    def __init__(self,meta):
        self.meta=meta
        self.soup=BeautifulSoup((ROOT/meta['files'][0]['local_file']).read_bytes(),'html.parser')
        self.contexts={}
        for c in self.soup.find_all('xbrli:context'):
            def txt(name):
                t=c.find(name);return t.get_text(strip=True) if t else None
            self.contexts[c['id']]={'start':txt('xbrli:startdate'),'end':txt('xbrli:enddate'),
                'instant':txt('xbrli:instant'),'dim':bool(c.find('xbrli:segment'))}
        self.facts={}
        for t in self.soup.find_all('ix:nonfraction'):
            val=number(t.get_text('',strip=True))
            if val is None or t.get('xsi:nil')=='true':continue
            if t.get('sign')=='-':val=-val
            self.facts.setdefault(t.get('name','').lower(),[]).append((t.get('contextref'),val))

    def statement(self,kind):
        required={'bs':['us-gaap:Assets','us-gaap:StockholdersEquity'],
                  'cf':['us-gaap:NetCashProvidedByUsedInOperatingActivities','us-gaap:DepreciationAndAmortization']}[kind]
        t=next(t for t in self.soup.select('table') if all(t.find('ix:nonfraction',{'name':n}) for n in required))
        return [[c.get_text(' ',strip=True) for c in tr.find_all(['td','th'],recursive=False)] for tr in t.find_all('tr')]

    def get(self,names,start=None,end=None,instant=None,dimensions=False):
        if isinstance(names,str):names=[names]
        for name in names:
            for context,val in self.facts.get(name.lower(),[]):
                c=self.contexts.get(context,{})
                if (c.get('dim') and not dimensions):continue
                if instant is not None and c.get('instant')!=instant:continue
                if start is not None and c.get('start')!=start:continue
                if end is not None and c.get('end')!=end:continue
                return val
        return None

filings={m['quarter']:Filing(m) for m in manifest['filings']}
BS={
 'cash':'CashAndCashEquivalentsAtCarryingValue','receivables':'AccountsNotesAndLoansReceivableNetCurrent',
 'inventory':'InventoryNet','current_assets':'AssetsCurrent','ppe':'PropertyPlantAndEquipmentNet',
 'goodwill':'Goodwill','rou_assets':'OperatingLeaseRightOfUseAsset','assets':'Assets',
 'current_liabilities':'LiabilitiesCurrent','long_debt':'LongTermDebtNoncurrent',
 'lease_current':'OperatingLeaseLiabilityCurrent','lease_noncurrent':'OperatingLeaseLiabilityNoncurrent',
 'equity':'StockholdersEquity','retained_earnings':'RetainedEarningsAccumulatedDeficit',
 'treasury_stock':'TreasuryStockValue','intangibles':'FiniteLivedIntangibleAssetsNet',
 'short_debt':'ShortTermBorrowings','current_debt':'LongTermDebtCurrent',
}
BS_LABELS={'cash':'Cash and equivalents','receivables':'Accounts and notes receivable',
 'inventory':'Inventories, at cost, not in excess of market','current_assets':'Total current assets',
 'ppe':'Net property and equipment','goodwill':'Goodwill','rou_assets':'Lease right-of-use asset, net',
 'assets':'Total assets','current_liabilities':'Total current liabilities','long_debt':'Long-term debt',
 'lease_current':'Lease liability','lease_noncurrent':'Long-term lease liability',
 'equity':'Total shareholders’ equity (deficit)','retained_earnings':'Retained earnings',
 'short_debt':'Short-term borrowings','current_debt':'Short-term borrowings and current maturities of long-term debt'}
CF={'cfo':'NetCashProvidedByUsedInOperatingActivities','capex':'PaymentsToAcquirePropertyPlantAndEquipment',
 'da':'DepreciationAndAmortization','dividends_paid':'PaymentsOfDividendsCommonStock',
 'buybacks':'PaymentsForRepurchaseOfCommonStock','cfi':'NetCashProvidedByUsedInInvestingActivities',
 'cff':'NetCashProvidedByUsedInFinancingActivities'}
CF_LABELS={'cfo':'Cash provided by operations','capex':'Capital expenditures','da':'Depreciation and amortization',
 'dividends_paid':'Common stock dividends','buybacks':'Treasury stock purchases',
 'cfi':'Cash used for investing activities','cff':'Cash used for financing activities'}
def cf_value(f,metric,ytd=False):
    index=2 if ytd and not f.meta['quarter'].endswith(('Q1','Q4')) else 0
    v=row_value(f.statement('cf'),CF_LABELS[metric],index)
    if v is not None and metric in ['capex','dividends_paid','buybacks']:v=abs(v)
    return v
IS={
 'revenue':'TOTAL REVENUES','franchise_revenue':'Revenues from franchised restaurants',
 'company_revenue':'Sales by Company-owned and operated restaurants','other_revenue':'Other revenues',
 'franchise_cost':'Franchised restaurants-occupancy expenses',
 'company_cost':'Company-owned and operated restaurant expenses','other_restaurant_cost':'Other restaurant expenses',
 'sga_da':'Depreciation and amortization','sga_other':'Other','other_operating_cost':'Other operating (income) expense, net',
 'operating_income':'OPERATING INCOME','interest_expense':'Interest expense',
 'nonoperating_cost':'Nonoperating (income) expense, net','pretax':'Income before provision for income taxes',
 'tax':'Provision for income taxes','net_income':'NET INCOME','diluted_eps':'EARNINGS PER SHARE-DILUTED',
 'diluted_shares':'Weighted average shares outstanding-diluted'}
def find_value(table,label,index=0):
    v=row_value(table,label,index)
    if v is None and 'Company-owned and operated' in label:
        v=row_value(table,label.replace('Company-owned and operated','Company-operated'),index)
    return v

data=[]
checks=[]
for key,release in sorted(releases.items()):
    f=filings[key];year=int(key[:4]);quarter=int(key[-1]);end=f.meta['period_end']
    start=f'{year}-{(quarter-1)*3+1:02d}-01';ystart=f'{year}-01-01'
    table=next((t for t in release['tables'] if any('CONDENSED CONSOLIDATED STATEMENT OF INCOME' in ' '.join(row) for row in t)
                 and any('Quarters Ended' in ' '.join(row) for row in t) and not any('Nine Months Ended' in ' '.join(row) or 'Six Months Ended' in ' '.join(row) or 'Years Ended' in ' '.join(row) for row in t)), None)
    if table is None:
        table=next(t for t in release['tables'] if any(r and r[0]=='TOTAL REVENUES' for r in t)
                   and any('Quarters Ended' in ' '.join(row) for row in t)
                   and not any('Nine Months Ended' in ' '.join(row) or 'Six Months Ended' in ' '.join(row) or 'Years Ended' in ' '.join(row) for row in t))
    row={'quarter':key,'period_end':end,'release_file':release['local_file'],'release_url':release['source_url'],
         'filing_file':f.meta['files'][0]['local_file'],'pdf_file':f.meta['files'][1]['local_file'],
         'filing_url':f.meta['files'][0]['source_url'],'filing_date':f.meta['filing_date'],
         'cashflow_method':'reported single quarter' if quarter!=4 else 'full-year minus nine-months',
         'prior_year':{},'provenance':{}}
    for metric,label in IS.items():
        row[metric]=find_value(table,label)
        row['prior_year'][metric]=find_value(table,label,1)
        row['provenance'][metric]={'file':release['local_file'],'table':'Quarterly consolidated income statement','row':label}
    # Basic shares/EPS: use a quarter-specific filing fact; never subtract annual EPS.
    for metric,tag in [('basic_eps','EarningsPerShareBasic'),('basic_shares','WeightedAverageNumberOfSharesOutstandingBasic')]:
        row[metric]=f.get('us-gaap:'+tag,start=start,end=end)
        row['provenance'][metric]={'file':row['filing_file'],'tag':'us-gaap:'+tag,'start':start,'end':end}
    bs_table=f.statement('bs')
    for metric,tag in BS.items():
        # Visible statements take precedence over inconsistent dimensional XBRL facts.
        row[metric]=row_value(bs_table,BS_LABELS[metric]) if metric in BS_LABELS else f.get('us-gaap:'+tag,instant=end)
        if metric=='treasury_stock':
            match=next((r for r in bs_table if r and r[0].startswith('Common stock in treasury, at cost')),None)
            row[metric]=abs(next(v for v in (number(c) for c in match[1:]) if v is not None)) if match else None
        row['provenance'][metric]={'file':row['filing_file'],'tag':'us-gaap:'+tag,'instant':end}
    for metric,tag in CF.items():
        if quarter==4:
            annual=cf_value(f,metric,ytd=True)
            q3=cf_value(filings[f'{year}-Q3'],metric,ytd=True)
            row[metric]=annual-q3 if annual is not None and q3 is not None else None
            row['provenance'][metric]={'formula':'FY − 9M','annual_file':row['filing_file'],
                'nine_month_file':filings[f'{year}-Q3'].meta['files'][0]['local_file'],'annual':annual,'nine_months':q3}
        else:
            row[metric]=cf_value(f,metric)
            row['provenance'][metric]={'file':row['filing_file'],'tag':'us-gaap:'+tag,'start':start,'end':end}
    # Explicit reported total borrowing balance; absent short-term sublines stay null.
    row['debt']=row['long_debt']+(row['current_debt'] if row['current_debt'] is not None else 0)
    row['debt_definition']='Reported debt carrying amount; operating lease liabilities excluded.'
    row['liabilities']=row['assets']-row['equity']
    row['noncurrent_assets']=row['assets']-row['current_assets']
    row['net_debt']=row['debt']-row['cash']
    assert row['lease_current'] is not None and row['lease_noncurrent'] is not None, (key, 'missing lease context', end)
    row['leases']=row['lease_current']+row['lease_noncurrent']
    row['sga']=row['sga_da']+row['sga_other']
    row['restaurant_cost']=row['franchise_cost']+row['company_cost']+row['other_restaurant_cost']
    row['restaurant_profit']=row['revenue']-row['restaurant_cost']
    row['franchise_profit']=row['franchise_revenue']-row['franchise_cost']
    row['company_profit']=row['company_revenue']-row['company_cost']
    row['ebitda']=row['operating_income']+row['da'] if row['da'] is not None else None
    row['fcf']=row['cfo']-row['capex'] if row['cfo'] is not None and row['capex'] is not None else None
    row['nonoperating_income']=-row['nonoperating_cost']
    row['net_financial_income']=-row['interest_expense']-row['nonoperating_cost']
    for metric,numer,denom in [
        ('operating_margin','operating_income','revenue'),('net_margin','net_income','revenue'),
        ('restaurant_margin','restaurant_profit','revenue'),('ebitda_margin','ebitda','revenue'),
        ('franchise_margin','franchise_profit','franchise_revenue'),('company_margin','company_profit','company_revenue'),
        ('fcf_margin','fcf','revenue'),('fcf_conversion','fcf','net_income'),
        ('debt_assets','debt','assets'),('liabilities_assets','liabilities','assets'),
        ('current_ratio','current_assets','current_liabilities'),('interest_coverage','operating_income','interest_expense')]:
        row[metric]=row[numer]/row[denom] if row[numer] is not None and row[denom] else None
    row['debt_equity']=row['debt']/row['equity'] if row['equity']>0 else None
    row['net_debt_equity']=row['net_debt']/row['equity'] if row['equity']>0 else None
    # Comparable sales are already growth rates, not absolute sales.
    comps=next(t for t in release['tables'] if any('Quarters Ended' in ' '.join(r) for r in t)
               and any(r and r[0]=='U.S.' for r in t))
    for metric,label in [('us_comps','U.S.'),('iom_comps','International Operated Markets'),
        ('idl_comps','International Developmental Licensed Markets')]:
        row[metric]=row_value(comps,label)
    row['global_comps']=row_value(comps,'Total Company')
    if row['global_comps'] is None:row['global_comps']=row_value(comps,'Total')
    row['restaurants']=f.get('us-gaap:NumberOfRestaurants',instant=end)
    # Reconcile core quarter facts against the original release (allow reported rounding).
    for metric,tag in [('revenue','us-gaap:Revenues'),('operating_income','us-gaap:OperatingIncomeLoss'),
                       ('net_income','us-gaap:NetIncomeLoss')]:
        v=f.get(tag,start=start,end=end)
        if v is not None:assert abs(v-row[metric])<=1.1,(key,metric,v,row[metric])
    for name,delta in [('revenue_streams',row['revenue']-row['franchise_revenue']-row['company_revenue']-row['other_revenue']),
        ('income_bridge',row['operating_income']-row['interest_expense']-row['nonoperating_cost']-row['pretax']),
        ('tax_bridge',row['pretax']-row['tax']-row['net_income'])]:
        assert abs(delta)<=1.1,(key,name,delta)
        checks.append({'quarter':key,'check':name,'difference_usd_millions':round(delta,3),'pass':True})
    assert row['assets']>0 and row['cash']>=0 and row['debt']>0,(key,'balance sheet invalid')
    data.append(row)

out={'company':"McDonald's Corporation",'ticker':'MCD','as_of':'2026-12-25',
     'units':{'money':'USD millions','shares':'million shares','eps':'USD/share','comps':'percent'},
     'quarters':data,'checks':checks,
     'notes':[
      'Q4 earnings come directly from the quarterly earnings release; Q4 cash flows and total D&A are FY less 9M.',
      '2026 Q3 10-Q cash-flow statement presents both the quarter ended September 30 and nine-month year-to-date columns; the dashboard uses the reported single-quarter column, consistent with prior 10-Q extracts. Nine-month totals are not treated as quarterly cash flow.',
      'Cash-flow total D&A is used for EBITDA; the D&A line within SG&A is only a subset and must not be substituted.',
      'Restaurant contribution = revenue less restaurant operating/occupancy costs; this is an analytical subtotal, not a reported GAAP gross profit.',
      'Debt/Equity and Net Debt/Equity are N/M when equity is non-positive; missing fields remain null.',
      'Source documents round USD amounts to millions (2023 releases also use tenths); small bridges can differ by USD 1 million.',
      'Revenue and expenses are quarterly flows, balance sheet values are quarter-end stocks; comparisons do not mix these grains.',
      'Quarterly basic EPS and basic shares unavailable in the annual filing remain null; annual EPS is never subtracted to infer Q4 EPS.',
      'FX transaction income is included in nonoperating income/expense; a consolidated standalone FX P/L is not consistently separately disclosed.',
     ]}
(ROOT/'financial_data.json').write_text(json.dumps(out,ensure_ascii=False,indent=2))
for r in data:
    missing=[k for k in ['da','cfo','capex','basic_eps','basic_shares','global_comps','restaurants'] if r[k] is None]
    print(r['quarter'],'revenue',r['revenue'],'assets',r['assets'],'debt',r['debt'],'FCF',r['fcf'],'missing',missing)
print('Reconciliation checks passed:',len(checks))
