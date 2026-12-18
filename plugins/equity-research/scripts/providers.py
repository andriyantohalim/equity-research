"""Conservative SEC GAAP annual/standalone-quarter facts and authorized daily data.
No credential storage, paid services, or implicit live data.
"""
import argparse
import csv
import datetime as dt
import hashlib
import json
import os
import re
import time
from pathlib import Path
from urllib.request import Request
from security_guard import sec_open as urlopen, read_json
from guardrail_engine import load_policy
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from research import validate, write
from acquisition_fallback import ProviderUnavailable, acquire
from availability import record
from numeric_guard import finite

SEC_TICKERS="https://www.sec.gov/files/company_tickers_exchange.json"
SEC_FACTS="https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"
# Conservative tag choices. Missing/conflicting values are null, never zero.
# duration: standalone annual flow, instant: period-end balance.
TAGS={
 "revenue":("duration",("RevenueFromContractWithCustomerExcludingAssessedTax","Revenues","SalesRevenueNet")),
 "gross_profit":("duration",("GrossProfit",)),
 "operating_income":("duration",("OperatingIncomeLoss",)),
 "net_income":("duration",("NetIncomeLoss",)),
 "cfo":("duration",("NetCashProvidedByUsedInOperatingActivities",)),
 "capex":("duration",("PaymentsToAcquirePropertyPlantAndEquipment",)),
 "assets":("instant",("Assets",)),
 "liabilities":("instant",("Liabilities",)),
 "equity":("instant",("StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest","StockholdersEquity")),
 "current_assets":("instant",("AssetsCurrent",)),
 "current_liabilities":("instant",("LiabilitiesCurrent",)),
 "cash":("instant",("CashAndCashEquivalentsAtCarryingValue",)),
 "diluted_shares":("duration",("WeightedAverageNumberOfDilutedSharesOutstanding",)),
 "eps":("duration",("EarningsPerShareDiluted",))
}
TAGS.update({
 "retained_earnings":("instant",("RetainedEarningsAccumulatedDeficit",)),
 "long_term_debt":("instant",("LongTermDebtNoncurrent",)),
 "receivables":("instant",("AccountsReceivableNetCurrent",)),
 "ppe_net":("instant",("PropertyPlantAndEquipmentNet",)),
 "depreciation":("duration",("Depreciation",)),
 "sga":("duration",("SellingGeneralAndAdministrativeExpense",)),
 "income_continuing_operations":("duration",("IncomeLossFromContinuingOperations",)),
})
def iso(x):
    return dt.date.fromisoformat(x)

def utc_now():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def valid_url(url):
    u=urlparse(url)
    return u.scheme=="https" and bool(u.hostname) and not u.username and not u.password and not u.query and not u.fragment

def sec_json(url,cache,agent,offline=False,ttl=86400):
    if url not in (SEC_TICKERS,) and not re.fullmatch(r"https://data\.sec\.gov/api/xbrl/companyfacts/CIK\d{10}\.json",url):
        raise ValueError("Unsupported SEC endpoint")
    path=Path(cache)/(hashlib.sha256(url.encode()).hexdigest()+".json")
    if path.exists():
        record=read_json(path)
        when=dt.datetime.fromisoformat(record["retrieved_at"])
        age=(dt.datetime.now(dt.timezone.utc)-when).total_seconds()
        if record.get("url")==url and (0<=age and (offline or age<=ttl)):
            return record
    if offline:
        raise ProviderUnavailable("missing","No cached SEC response")
    if not isinstance(agent,str) or not re.search(r"\S+@\S+\.\S+",agent) or "\n" in agent or "\r" in agent:
        raise ValueError("Set SEC_USER_AGENT to your organization and real contact email")
    request=Request(url,headers={"User-Agent":agent,"Accept":"application/json"})
    retries=load_policy()["execution"]["max_retries"]
    if type(retries) is not int or not 0<=retries<=2:
        raise ValueError("Invalid retry budget")
    for attempt in range(retries+1):
        # Below SEC fair-access limit per sequential process; coordinate across processes.
        time.sleep(.25)
        try:
            with urlopen(request,timeout=30) as response:
                raw=response.read(50_000_001)
                if len(raw)>50_000_000:
                    raise ValueError("SEC response exceeds size limit")
                payload=json.loads(raw)
            record={"url":url,"retrieved_at":utc_now(),"data":payload}
            path.parent.mkdir(parents=True,exist_ok=True)
            temp=path.with_name(path.name+".tmp."+str(os.getpid()))
            write(temp,record)
            temp.replace(path)
            return record
        except HTTPError as exc:
            if exc.code not in (429,500,502,503,504) or attempt==retries:
                raise ProviderUnavailable({401:"access_denied",403:"access_denied",402:"subscription_required",404:"missing",429:"rate_limited"}.get(exc.code,"provider_error"),"SEC HTTP "+str(exc.code)) from exc
            retry=exc.headers.get("Retry-After","")
            delay=max(2**attempt,int(retry)) if retry.isdigit() else 2**attempt
            if delay>60:
                raise ProviderUnavailable("rate_limited","SEC requested a longer retry delay; stop")
            time.sleep(delay)
        except (URLError,TimeoutError) as exc:
            if attempt==retries:
                raise ProviderUnavailable("provider_error","SEC network unavailable") from exc
            time.sleep(2**attempt)
    raise ProviderUnavailable("provider_error","SEC retrieval failed")

def resolve(payload,ticker,exchange=None):
    fields=payload["fields"]
    rows=[]
    for values in payload["data"]:
        row=dict(zip(fields,values))
        if str(row.get("ticker","")).upper()==ticker.upper() and (not exchange or str(row.get("exchange","")).casefold()==exchange.casefold()):
            rows.append(row)
    if len(rows)!=1:
        raise ValueError("Ticker must resolve uniquely in SEC listing map; specify exchange or verify manually")
    row=rows[0]
    cik=str(int(row["cik"])).zfill(10)
    if not row.get("exchange") or not row.get("name"):
        raise ValueError("Incomplete SEC identity")
    return {"issuer":row["name"],"ticker":row["ticker"],"exchange":row["exchange"],"currency":"USD","cik":cik}

def _period_facts(payload,security,as_of,retrieved_at,years=5,period_type='annual'):
    """Latest eligible filing accession per end date; never mix accessions.
    GAAP USD only; no YTD subtraction, custom tags or tax/total-debt inference.
    """
    if str(int(payload["cik"])).zfill(10)!=security["cik"]:
        raise ValueError("Company facts CIK mismatch")
    if security["currency"]!="USD":
        raise ValueError("Only USD US-GAAP annual mapping is supported")
    cutoff=iso(as_of)
    gaap=payload.get("facts",{}).get("us-gaap",{})
    candidates={}
    notes=[]
    for metric,(kind,tags) in TAGS.items():
        unit="shares" if metric=="diluted_shares" else "USD/shares" if metric=="eps" else "USD"
        for rank,tag in enumerate(tags):
            for item in gaap.get(tag,{}).get("units",{}).get(unit,[]):
                try:
                    end,filed=iso(item["end"]),iso(item["filed"])
                    accession=item["accn"]
                    forms=('10-K','10-K/A') if period_type=='annual' else ('10-Q','10-Q/A')
                    if item["form"] not in forms or not re.fullmatch(r"\d{10}-\d{2}-\d{6}",accession) or not end<=filed<=cutoff or not finite(item["val"]):
                        continue
                    if kind=="duration":
                        lo,hi=(330,400) if period_type=='annual' else (75,105)
                        if not lo<=(end-iso(item["start"])).days<=hi:
                            continue
                    elif item.get("start"):
                        continue
                    key=(item["end"],item["filed"],accession)
                    candidates.setdefault(key,{}).setdefault(metric,{}).setdefault(rank,set()).add(item["val"])
                except (KeyError,TypeError,ValueError):
                    continue
    # Annual periods are anchored to actual annual-duration facts.
    anchors={end for (end,filed,acc),metrics in candidates.items() if any(m in metrics for m in ("revenue","net_income","cfo"))}
    sources={}
    rows=[]
    provenance=[]
    for end in sorted(anchors)[-years:]:
        # Choose latest accession containing annual-duration evidence, not a later instant-only fact.
        keys=[k for k,m in candidates.items() if k[0]==end and any(v in m for v in ("revenue","net_income","cfo"))]
        key=max(keys,key=lambda k:(k[1],k[2]))
        _,filed,acc=key
        sid="sec-"+acc
        sources[sid]={"id":sid,"url":"https://www.sec.gov/Archives/edgar/data/"+str(int(security["cik"]))+"/"+acc.replace("-","")+"/"+acc+"-index.htm","retrieved_at":retrieved_at,"published_on":filed}
        row={"period_end":end,"available_on":filed,"period_type":period_type,"currency":"USD","source_id":sid}
        tags_used={}
        for metric,(_,tags) in TAGS.items():
            by_rank=candidates[key].get(metric,{})
            value=None
            if by_rank:
                rank=min(by_rank)
                values=by_rank[rank]
                if len(values)==1:
                    value=next(iter(values))
                    if metric in ("capex","assets","cash","current_assets","current_liabilities","diluted_shares","long_term_debt","receivables","ppe_net","depreciation","sga") and value<0:
                        value=None
                    if value is not None:
                        tags_used[metric]=tags[rank]
                else:
                    notes.append(end+" conflicting values for "+metric)
            row[metric]=value
        # Do not keep an apparently mismatched consolidated balance equation.
        a,l,e=[row[k] for k in ("assets","liabilities","equity")]
        if all(finite(v) for v in (a,l,e)) and abs(a-l-e)>max(1,abs(a)*.005):
            notes.append(end+" balance mismatch; equity withheld for review")
            row["equity"]=None
            tags_used.pop("equity",None)
        provenance.append({"period_end":end,"period_type":period_type,"accession":acc,"metric_tags":tags_used})
        rows.append(row)
    if not rows:
        notes.append('No supported '+period_type+' US-GAAP facts before cutoff')
    return rows,list(sources.values()),provenance,notes

def annual_facts(payload,security,as_of,retrieved_at,years=5):
    return _period_facts(payload,security,as_of,retrieved_at,years,'annual')

def quarterly_facts(payload,security,as_of,retrieved_at,quarters=8):
    """Only directly reported 75-105-day 10-Q flows. Q2/Q3 YTD cash flow is not a quarter.

    No inferred Q4, debt totals, stock splits or restatement reconciliation. Missing
    CFO/capex remains null when only cumulative observations are disclosed.
    """
    if type(quarters) is not int or not 1<=quarters<=20:raise ValueError('Quarter count must be 1-20')
    return _period_facts(payload,security,as_of,retrieved_at,quarters,'quarter')

def csv_prices(path,security,as_of,source_url,retrieved_at,price_basis):
    if not valid_url(source_url):
        raise ValueError("Use credential-free HTTPS source URL without query/fragment")
    timestamp=dt.datetime.fromisoformat(retrieved_at.replace("Z","+00:00"))
    if timestamp.tzinfo is None:
        raise ValueError("Market source retrieval timestamp must include timezone")
    if price_basis not in ("raw","split_adjusted","total_return_adjusted"):
        raise ValueError("Unknown adjustment basis")
    rows=[]
    seen=set()
    cutoff=iso(as_of)
    excluded=0
    with Path(path).open(encoding="utf-8-sig",newline="") as stream:
        reader=csv.DictReader(stream)
        cols={"date","open","high","low","close","volume"}
        if not reader.fieldnames or not cols<=set(reader.fieldnames):
            raise ValueError("CSV requires lowercase date,open,high,low,close,volume")
        for row in reader:
            day=iso(row["date"])
            if day>cutoff:
                excluded+=1
                continue
            if day in seen:
                raise ValueError("Duplicate price date")
            seen.add(day)
            nums={k:float(row[k]) for k in cols-{"date"}}
            if not all(finite(v) for v in nums.values()) or not 0<nums["low"]<=min(nums["open"],nums["close"])<=max(nums["open"],nums["close"])<=nums["high"] or nums["volume"]<0:
                raise ValueError("Invalid OHLCV on "+row["date"])
            if row.get("ticker") and row["ticker"].upper()!=security["ticker"].upper():
                raise ValueError("CSV ticker mismatch")
            if row.get("currency") and row["currency"]!=security["currency"]:
                raise ValueError("CSV currency mismatch")
            rows.append({"date":day.isoformat(),**nums,"source_id":"market-csv"})
    return sorted(rows,key=lambda x:x["date"]),{"id":"market-csv","url":source_url,"retrieved_at":retrieved_at},excluded

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--ticker",required=True)
    p.add_argument("--exchange")
    p.add_argument("--as-of",required=True)
    p.add_argument("--cache",default="output/provider-cache")
    p.add_argument("--offline",action="store_true")
    p.add_argument("--years",type=int,default=5)
    p.add_argument("--prices-csv")
    p.add_argument("--price-source")
    p.add_argument("--price-retrieved-at")
    p.add_argument("--price-basis",choices=("raw","split_adjusted","total_return_adjusted"))
    p.add_argument("--out",required=True)
    a=p.parse_args()
    try:
        if not 1<=a.years<=20 or iso(a.as_of)>dt.datetime.now(dt.timezone.utc).date():
            raise ValueError("Invalid years or future as-of date")
        agent=os.environ.get("SEC_USER_AGENT")
        listing=sec_json(SEC_TICKERS,a.cache,agent,a.offline)
        security=resolve(listing["data"],a.ticker,a.exchange)
        raw, availability = acquire([("SEC company facts",lambda:sec_json(SEC_FACTS.format(cik=security["cik"]),a.cache,agent,a.offline))])
        financials,sources,provenance,notes=[],[],[],[]
        if raw is not None:
            financials,sources,provenance,notes=annual_facts(raw["data"],security,a.as_of,raw["retrieved_at"],a.years)
            quarters,quarter_sources,quarter_provenance,quarter_notes=quarterly_facts(raw['data'],security,a.as_of,raw['retrieved_at'])
            financials=sorted(financials+quarters,key=lambda r:(r['period_end'],r['period_type']))
            sources=list({s['id']:s for s in sources+quarter_sources}.values())
            provenance+=quarter_provenance;notes+=quarter_notes
            if not financials:
                availability=record("missing","No supported annual facts",availability["attempts"])
            else:
                availability=record("partial","Annual and directly reported quarter facts; verify missing fields, filing basis and coverage",availability["attempts"])
        else:
            notes.append("SEC company facts unavailable; preserve independently sourced datasets.")
        datasets={"financials":availability}
        prices=[]
        if a.prices_csv:
            if not all((a.price_source,a.price_retrieved_at,a.price_basis)):
                raise ValueError("CSV requires source, retrieval timestamp and adjustment basis")
            prices,source,excluded=csv_prices(a.prices_csv,security,a.as_of,a.price_source,a.price_retrieved_at,a.price_basis)
            if prices:
                sources.append(source)
                datasets["prices"]=record("partial","CSV history requires coverage and session verification",[{"provider":"authorized CSV","outcome":"success"}])
            else:
                datasets["prices"]=record("missing","No eligible CSV rows",[{"provider":"authorized CSV","outcome":"missing"}])
            if excluded:
                notes.append(str(excluded)+" post-cutoff bars excluded")
        else:
            notes.append("No authorized market price data provided")
            datasets["prices"]=record("missing","No authorized market price data provided")
        # Current SEC listing map is not historical listing proof.
        notes.extend(["Verify listing/share class and reporting currency against filings; current SEC listing map is not historical identity proof.",
                      "Annual and directly reported standalone quarters only; verify original filings, restatements and missing data.",
                      "CSV identity, corporate-action basis, licensing and latest completed session require external verification; no current-price attestation.",
                      "Cumulative YTD cash flows are not standalone quarters; missing quarterly fields remain null.",
                      "News, sentiment, market EV inputs and forecasts require separate sources."])
        d={"schema_version":2,"data_availability":{"datasets":datasets},"security":security,"as_of":a.as_of,"sources":sources,"financials":financials,"prices":prices,
           "price_basis":a.price_basis or "raw","synthetic":False,
           "provider_metadata":{"listing_url":listing["url"],"listing_retrieved_at":listing["retrieved_at"],
             "facts_url":raw["url"] if raw else None,"facts_retrieved_at":raw["retrieved_at"] if raw else None,"financial_provenance":provenance,"limitations":notes}}
        gate=validate(d)
        write(a.out,d)
        write(str(a.out)+".validation.json",gate)
        print(json.dumps({"status":"blocked" if gate["errors"] else "partial","coverage":gate.get("coverage"),"warnings":notes+gate["warnings"],"errors":gate["errors"]},indent=2))
        return 2 if gate["errors"] else 0
    except (ValueError,KeyError,TypeError,OSError,OverflowError,AttributeError) as exc:
        print("ERROR:",exc)
        return 2

if __name__=="__main__":
    raise SystemExit(main())
