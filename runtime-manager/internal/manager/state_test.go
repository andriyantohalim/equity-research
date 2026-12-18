package manager
import("context";"errors";"os";"path/filepath";"strings";"testing")
func TestTransactionAndCacheReuse(t *testing.T){
 root,_:=filepath.EvalSymlinks(t.TempDir());state:=filepath.Join(root,"state")
 pkg:=filepath.Join(root,"package");if e:=os.Mkdir(pkg,0700);e!=nil{t.Fatal(e)}
 for _,group:=range []string{".codex-plugin","scripts","policies","schemas","skills","references","examples","assets","templates","constraints","evals","com.github.copilot"}{if e:=os.Mkdir(filepath.Join(pkg,group),0700);e!=nil{t.Fatal(e)}}
 for path,body:=range map[string]string{"plugin.json":"{}","requirements-reporting.txt":"numpy>=1\n","requirements-guardrails.txt":"jsonschema[format]>=4\n"}{if e:=os.WriteFile(filepath.Join(pkg,path),[]byte(body),0600);e!=nil{t.Fatal(e)}}
 manifest:=filepath.Join(root,"manifest.json")
 body:="{\"schema\":1,\"plugin\":\"equity-research\",\"profiles\":{\"research\":{\"provider\":\"uv\",\"extends\":\"\",\"requirements\":[\"requirements-reporting.txt\",\"requirements-guardrails.txt\"],\"qualification\":[\"analytics\",\"exports\"]}}}"
 if e:=os.WriteFile(manifest,[]byte(body),0600);e!=nil{t.Fatal(e)}
 uv:=filepath.Join(root,"uv");lock:=filepath.Join(root,"lock")
 if e:=os.WriteFile(uv,[]byte("fixture"),0700);e!=nil{t.Fatal(e)}
 h:=strings.Repeat("a",64)
 if e:=os.WriteFile(lock,[]byte("numpy==2.5.5 --hash=sha256:"+h+"\njsonschema==4.26.0 --hash=sha256:"+h+"\n"),0600);e!=nil{t.Fatal(e)}
 plan:=func()Plan{p,e:=NewPlan(manifest,"research",pkg,state,"3.12.12",uv,lock);if e!=nil{t.Fatal(e)};return p}
 p:=plan();installs:=0;fail:=false
 runner:=runnerFunc(func(_ context.Context,bin string,args,env []string,dir string)(string,error){
  text:=strings.Join(args," ")
  switch{
  case strings.Contains(text,"python install"):installs++;return "",nil
  case strings.Contains(text,"python find"):
   py:=filepath.Join(state,"python","fixture");return py,os.WriteFile(py,[]byte("fixture"),0700)
  case strings.Contains(text,"--no-project"):
   target:=args[len(args)-1];if e:=os.MkdirAll(filepath.Dir(venvPython(target)),0700);e!=nil{return "",e};return "",os.WriteFile(venvPython(target),[]byte("fixture"),0700)
  case strings.Contains(text,"sys.version_info"):return p.Python,nil
  case strings.Contains(text,"runtime_qualification.py"):
   if fail{return "",errors.New("fixture qualification failure")}
   return "{\"core_qualified\":true,\"export_qualified\":true,\"fundamentals_sha256\":\""+h+"\"}",nil
  default:return "",nil
  }
 })
 apply:=func(p Plan)(Receipt,error){return Apply(context.Background(),p,p.ID(),p.UV.SHA256,p.Lock.SHA256,runner)}
 first,e:=apply(p);if e!=nil||installs!=1{t.Fatal(first,e,installs)}
 second,e:=apply(p);if e!=nil||installs!=1||first.Environment!=second.Environment{t.Fatal(second,e,installs)}
 // A package-only change must requalify without reinstalling.
 if e=os.WriteFile(filepath.Join(pkg,"skills","changed.md"),[]byte("revision"),0600);e!=nil{t.Fatal(e)}
 changed:=plan();fail=true
 if _,e=apply(changed);e==nil{t.Fatal("failed requalification accepted")}
 prev,e:=readActive(state);if e!=nil||prev.PackageSHA256!=first.PackageSHA256{t.Fatal(prev,e)}
 fail=false;updated,e:=apply(changed);if e!=nil||updated.Environment!=first.Environment||updated.PackageSHA256==first.PackageSHA256||installs!=1{t.Fatal(updated,e)}
 // A lock change triggers a new environment; a failure keeps the prior active pointer.
 if e=os.WriteFile(lock,[]byte("numpy==2.5.6 --hash=sha256:"+h+"\njsonschema==4.26.0 --hash=sha256:"+h+"\n"),0600);e!=nil{t.Fatal(e)}
 newPlan:=plan();fail=true;if _,e=apply(newPlan);e==nil{t.Fatal("failed new environment published")}
 prev,e=readActive(state);if e!=nil||prev.Environment!=first.Environment{t.Fatal(prev,e)}
 unlock,e:=acquireState(state);if e!=nil{t.Fatal(e)};defer unlock()
 if _,e=apply(newPlan);e==nil{t.Fatal("concurrent install accepted")}
}
