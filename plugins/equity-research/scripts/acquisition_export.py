"""One deterministic data-only acquisition export. No investment conclusions."""
import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import tempfile
import zipfile
from research import read,validate,METRICS
from data_quality import inspect
from output_guard import ensure_safe_output
from security_guard import scan
from guardrail_engine import digest

FINANCIAL=("period_type","period_end","available_on","currency","source_id",*METRICS)
PRICE=("date","open","high","low","close","volume","source_id")
SOURCE=("id","url","published_on","retrieved_at")

def export(snapshot,target):
    import xlsxwriter
    gate=validate(snapshot)
    if gate["errors"] or scan(snapshot):raise ValueError("Invalid or unsafe snapshot")
    ensure_safe_output(snapshot,None)
    target=Path(target)
    if target.suffix.lower()!=".zip" or target.exists():raise ValueError("New ZIP target required")
    target.parent.mkdir(parents=True,exist_ok=True)
    def encoded(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        root=Path(tmp); workbook=root/"acquisition.xlsx"
        with xlsxwriter.Workbook(str(workbook),{"strings_to_formulas":False,"strings_to_urls":False}) as book:
            book.set_properties({"created":dt.datetime(2000,1,1),"title":"Acquisition data"})
            header=book.add_format({"bold":True,"bg_color":"#183A51","font_color":"white"})
            def sheet(name,fields,rows):
                w=book.add_worksheet(name);w.freeze_panes(1,0)
                w.write_row(0,0,fields,header);w.set_column(0,len(fields)-1,19)
                for i,row in enumerate(rows,1):
                    for j,key in enumerate(fields):
                        v=row.get(key)
                        if v is None:continue
                        if isinstance(v,str):w.write_string(i,j,v)
                        elif type(v) in (float,int):w.write_number(i,j,v)
                        else:raise ValueError("Unexpected export field")
                w.autofilter(0,0,len(rows),len(fields)-1)
            sheet("Annual",FINANCIAL,[r for r in snapshot["financials"] if r["period_type"]=="annual"])
            sheet("Quarters",FINANCIAL,[r for r in snapshot["financials"] if r["period_type"]=="quarter"])
            sheet("Prices",PRICE,snapshot["prices"])
            sheet("Sources",SOURCE,snapshot["sources"])
            sheet("Coverage",("field","value"),[{"field":"snapshot_sha256","value":digest(snapshot)},
                {"field":"currency","value":snapshot["security"]["currency"]},{"field":"as_of","value":snapshot["as_of"]},
                {"field":"price_basis","value":snapshot["price_basis"]},{"field":"validation","value":gate["status"]},
                {"field":"verification","value":"not_independently_verified"}])
        files={"research.json":encoded(snapshot),"validation.json":encoded(gate),
               "data-quality.json":encoded(inspect(snapshot)),"acquisition.xlsx":workbook.read_bytes()}
        files["manifest.json"]=encoded({"version":1,"snapshot_sha256":digest(snapshot),
                    "files":{k:hashlib.sha256(v).hexdigest() for k,v in sorted(files.items())}})
        stage=root/"package.zip"
        with zipfile.ZipFile(stage,"w",compression=zipfile.ZIP_STORED) as z:
            for name,body in sorted(files.items()):
                info=zipfile.ZipInfo(name,(2000,1,1,0,0,0));info.create_system=3;info.external_attr=0o100644<<16
                z.writestr(info,body)
        os.link(stage,target)
    return target

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",required=True);p.add_argument("--out",required=True)
    a=p.parse_args();export(read(a.input),a.out)
if __name__=="__main__":main()
