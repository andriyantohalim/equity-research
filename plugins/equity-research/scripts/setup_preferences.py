"""Optional preferences, never runtime readiness, authorization or report consent."""
import argparse,json,os,tempfile
from pathlib import Path
from setup_state import _file

DEFAULT={"schema":1,"execution":"auto","research_scope":"standard","currency":"native","formats":["pdf"],"data_sources":"public"}
CHOICES={"execution":("auto","local","limited"),"research_scope":("standard","targeted","offer_advanced"),
         "currency":("native","USD","SGD","EUR","GBP","JPY","TWD","HKD"),
         "data_sources":("public","authorized","supplied")}
FORMATS=("pdf","docx","xlsx","pptx","html","markdown")
def validate(data):
    if not isinstance(data,dict) or set(data)!=set(DEFAULT) or type(data["schema"]) is not int or data["schema"]!=1:
        raise ValueError("Exact preference schema required")
    if any(data[k] not in v for k,v in CHOICES.items()):
        raise ValueError("Unknown preference")
    formats=data["formats"]
    if not isinstance(formats,list) or not formats or any(x not in FORMATS for x in formats) or len(set(formats))!=len(formats):
        raise ValueError("Invalid report formats")
    return dict(data,formats=list(formats))

def path_for(root):
    path=_file(root).with_name("preferences.json")
    if path.is_symlink():raise ValueError("Symlinked preferences")
    return path

def load(root):
    path=path_for(root)
    if not path.exists():return validate(DEFAULT)
    if not path.is_file() or path.stat().st_size>8192:raise ValueError("Invalid preferences file")
    return validate(json.loads(path.read_text(encoding="utf-8")))

def save(root,data):
    data=validate(data);path=path_for(root)
    path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    fd,tmp=tempfile.mkstemp(dir=path.parent,prefix=".preferences-")
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as f:
            json.dump(data,f,sort_keys=True);f.flush();os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
    return data

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--state-root",required=True)
    p.add_argument("--save",help="Explicitly selected preferences JSON file");a=p.parse_args()
    try:
        data=save(a.state_root,json.loads(Path(a.save).read_text(encoding="utf-8"))) if a.save else load(a.state_root)
        print(json.dumps({"preferences":data,"authorization":"not_granted","report_consent":"separate_request"}));return 0
    except (ValueError,OSError,TypeError,KeyError):return 2
if __name__=="__main__":raise SystemExit(main())
