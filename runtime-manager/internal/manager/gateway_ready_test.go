package manager
import("context";"os";"path/filepath";"strings";"testing")
func TestGatewayReadyCandidateAndTampering(t *testing.T){
 root,_:=filepath.EvalSymlinks(t.TempDir());pkg:=filepath.Join(root,"plugin");state:=filepath.Join(root,"data")
 for _,d:=range []string{pkg,state}{if e:=os.Mkdir(d,0700);e!=nil{t.Fatal(e)}}
 for _,d:=range []string{".codex-plugin","scripts","policies","schemas","skills","references","examples","assets","templates","constraints","evals","com.github.copilot"}{if e:=os.Mkdir(filepath.Join(pkg,d),0700);e!=nil{t.Fatal(e)}}
 write:=func(path,body string){if e:=os.WriteFile(path,[]byte(body),0600);e!=nil{t.Fatal(e)}}
 for _,name:=range []string{"plugin.json","requirements-reporting.txt","requirements-guardrails.txt"}{write(filepath.Join(pkg,name),"fixture")}
 h:=strings.Repeat("a",64)
 lock:="mcp==2.3.0 --hash=sha256:"+h+"\n";uv:="fixture executable never run"
 for _,d:=range []string{"bin","python","cache","environments"}{if _,e:=safeChild(state,d);e!=nil{t.Fatal(e)}}
 folder:=filepath.Join(state,"environments","candidate-1")
 py:=venvPython(filepath.Join(folder,"venv"));if e:=os.MkdirAll(filepath.Dir(py),0700);e!=nil{t.Fatal(e)}
 write(py,"fixture interpreter")
 write(filepath.Join(folder,"requirements.lock"),lock)
 write(filepath.Join(state,"bin","uv-"+Digest([]byte(uv))),uv)
 pkgHash,e:=PackageDigest(pkg);if e!=nil{t.Fatal(e)}
 p:=Plan{Platform:platform(),Python:"3.12.12",UV:Input{SHA256:Digest([]byte(uv))},Lock:Input{SHA256:Digest([]byte(lock))}}
 receipt:=Receipt{1,"qualified",h,pkgHash,"candidate-1",p.Python,dependencyID(p),[]string{"locked_packages","analytics","exports","mcp"},"not_established"}
 if e=publish(state,receipt);e!=nil{t.Fatal(e)}
 observed:=InspectReadiness(pkg,state);if observed.Status!="restart_required"||!observed.RestartRequired||observed.ExecutionLevel!="withheld"{t.Fatal(observed)}
 calls:=0;runner:=runnerFunc(func(_ context.Context,bin string,args,env []string,dir string)(string,error){
  calls++;if bin!=py{t.Fatal("unexpected executable",bin)}
  text:=strings.Join(args," ");if strings.Contains(text,"sys.version_info"){return p.Python,nil}
  if strings.Contains(text,"runtime_qualification.py"){return "{\"core_qualified\":true,\"fundamentals_sha256\":\""+h+"\"}",nil}
  return "",nil
 })
 got,e:=BackendCandidate(context.Background(),pkg,state,runner);if e!=nil||got.Python!=py||calls!=3{t.Fatal(got,e,calls)}
 write(filepath.Join(folder,"requirements.lock"),lock+"numpy==2.5.5 --hash=sha256:"+h+"\n")
 if _,e=BackendCandidate(context.Background(),pkg,state,runner);e==nil||calls!=3{t.Fatal("tampered lock accepted")}
 write(filepath.Join(folder,"requirements.lock"),lock)
 d,e:=PlanDeactivate(pkg,state);if e!=nil{t.Fatal(e)}
 if e=Deactivate(d,"wrong");e==nil{t.Fatal("unapproved deactivation")}
 if e=Deactivate(d,d.ID());e!=nil{t.Fatal(e)}
 if _,e=os.Stat(py);e!=nil{t.Fatal("deactivation deleted interpreter",e)}
 if _,e=BackendCandidate(context.Background(),pkg,state,runner);e==nil{t.Fatal("deactivated backend accepted")}
 if observed:=InspectReadiness(pkg,state);observed.Status!="setup_required"{t.Fatal(observed)}
}
