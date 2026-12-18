package manager
import(
 "context"
 "encoding/json"
 "errors"
 "fmt"
 "os"
 "path/filepath"
 "regexp"
 "runtime"
 "strings"
)
var pin=regexp.MustCompile("^([a-zA-Z0-9_.-]+)==([a-zA-Z0-9.!+_-]+)( +--hash=sha256:[a-f0-9]{64})+$")
var requirementName=regexp.MustCompile("^[a-zA-Z0-9_.-]+")
var canonicalName=regexp.MustCompile("[-_.]+")
func normalize(s string)string{return canonicalName.ReplaceAllString(strings.ToLower(s),"-")}
func ParseLock(data []byte)(map[string]string,error){
 rows:=map[string]string{}
 for _,line:=range strings.Split(string(data),"\n"){
  line=strings.TrimSpace(line);if line==""||strings.HasPrefix(line,"#"){continue}
  match:=pin.FindStringSubmatch(line);if match==nil{return nil,errors.New("lock requires exact pins and SHA-256 hashes; no options, URLs or markers")}
  k:=normalize(match[1]);if _,ok:=rows[k];ok{return nil,errors.New("duplicate lock pin")};rows[k]=match[2]
  if len(rows)>1000{return nil,errors.New("too many lock entries")}
 }
 if len(rows)==0{return nil,errors.New("empty dependency lock")};return rows,nil
}
func verifyLock(p Plan,reviewed string)([]byte,map[string]string,error){
 if reviewed!=p.Lock.SHA256||!digestPattern.MatchString(reviewed){return nil,nil,errors.New("independently reviewed platform lock digest required")}
 b,e:=verifyInput(p.Lock,2<<20);if e!=nil{return nil,nil,e};rows,e:=ParseLock(b);if e!=nil{return nil,nil,e}
 for _,in:=range p.Requirements{
  data,e:=verifyInput(in,1<<20);if e!=nil{return nil,nil,e}
  for _,line:=range strings.Split(string(data),"\n"){
   line=strings.TrimSpace(line);if line==""||strings.HasPrefix(line,"#"){continue}
   k:=normalize(requirementName.FindString(line));if _,ok:=rows[k];!ok{return nil,nil,fmt.Errorf("missing required dependency %s",k)}
  }
 }
 return b,rows,nil
}
type Receipt struct{
 Schema int
 Status, PlanSHA256, PackageSHA256, Environment, Python, DependencySHA256 string
 Checks []string
 HostAcceptance string
}
func venvPython(dir string)string{if runtime.GOOS=="windows"{return filepath.Join(dir,"Scripts","python.exe")};return filepath.Join(dir,"bin","python")}
func validateApproval(p Plan,approved,uvHash,lockHash string)([]byte,map[string]string,error){
 if p.Provider!="uv"||approved!=p.ID(){return nil,nil,errors.New("explicit exact-plan approval required")}
 if uvHash!=p.UV.SHA256||!digestPattern.MatchString(uvHash){return nil,nil,errors.New("reviewed uv digest required")}
 // Recompute the plan from the current sources before executing any command.
 current,e:=NewPlan(p.Manifest.Path,p.Profile,p.Package,p.State,p.Python,p.UV.Path,p.Lock.Path)
 if e!=nil||current.ID()!=p.ID(){return nil,nil,errors.New("plan changed; regenerate and reapprove")}
 if _,e=verifyInput(p.UV,128<<20);e!=nil{return nil,nil,e}
 return verifyLock(p,lockHash)
}
func dependencyID(p Plan)string{
 // Independent of skill/code edits; qualification remains package-bound.
 row:=struct{Platform,Python,UV,Lock string}{p.Platform,p.Python,p.UV.SHA256,p.Lock.SHA256}
 b,_:=json.Marshal(row);return Digest(b)
}
func qualifyEnvironment(ctx context.Context,p Plan,python string,rows map[string]string,env []string,runner Runner)([]string,error){
 // Compare every locked package against actual installed metadata.
 expected,_:=json.Marshal(rows)
 code:="import importlib.metadata as m,json,sys; wanted=json.loads(sys.argv[1]); assert all(m.version(k)==v for k,v in wanted.items())"
 if _,e:=runner.Run(ctx,python,[]string{"-I","-B","-c",code,string(expected)},env,p.State);e!=nil{return nil,e}
 result,e:=runner.Run(ctx,python,[]string{"-E","-s","-B",filepath.Join(p.Package,"scripts","runtime_qualification.py"),"--exports"},env,p.State);if e!=nil{return nil,e}
 var q struct{Core bool `json:"core_qualified"`;Exports bool `json:"export_qualified"`;Digest string `json:"fundamentals_sha256"`}
 if json.Unmarshal([]byte(result),&q)!=nil||!q.Core||!q.Exports||!digestPattern.MatchString(q.Digest){return nil,errors.New("synthetic calculation or report qualification failed")}
 checks:=[]string{"locked_packages","analytics","exports"}
 for _,name:=range p.Qualification{if name=="mcp"{
  // Actual subprocess MCP protocol discovery, not just an import check.
  code:=`import asyncio,sys
from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters,stdio_client
async def probe():
    async with stdio_client(StdioServerParameters(command=sys.executable,args=["-B",sys.argv[1]])) as (r,w):
        async with ClientSession(r,w) as c:
            await c.initialize()
            tools={t.name for t in (await c.list_tools()).tools}
            assert {"runtime_status","qualify_runtime","generate_report","verify_report"} <= tools
asyncio.run(asyncio.wait_for(probe(),timeout=60))
`
  if _,e=runner.Run(ctx,python,[]string{"-I","-B","-c",code,filepath.Join(p.Package,"scripts","equity_mcp_server.py")},env,p.State);e!=nil{return nil,e};checks=append(checks,"mcp")
 }}
 now,e:=PackageDigest(p.Package);if e!=nil||now!=p.PackageSHA256{return nil,errors.New("package changed during qualification")}
 return checks,nil
}
func installEnvironment(ctx context.Context,p Plan,uvHash string,lock []byte,rows map[string]string,runner Runner)(Receipt,error){
 var r Receipt
 uv,py,env,e:=preparePython(ctx,p,uvHash,runner);if e!=nil{return r,e}
 envRoot,e:=safeChild(p.State,"environments");if e!=nil{return r,e}
 folder,e:=os.MkdirTemp(envRoot,"candidate-");if e!=nil{return r,e}
 lockFile:=filepath.Join(folder,"requirements.lock")
 if e=os.WriteFile(lockFile,lock,0600);e!=nil{return r,e}
 venv:=filepath.Join(folder,"venv")
 run:=func(args ...string)(string,error){return runner.Run(ctx,uv,append([]string{"--no-config","--cache-dir",filepath.Join(p.State,"cache")},args...),env,p.State)}
 if _,e=run("venv","--no-project","--no-python-downloads","--python",py,venv);e!=nil{return r,e}
 python:=venvPython(venv)
 if _,e=run("pip","sync","--python",python,"--require-hashes","--only-binary",":all:","--default-index","https://pypi.org/simple",lockFile);e!=nil{return r,e}
 if _,e=run("pip","check","--python",python);e!=nil{return r,e}
 checks,e:=qualifyEnvironment(ctx,p,python,rows,env,runner);if e!=nil{return r,e}
 return Receipt{1,"qualified",p.ID(),p.PackageSHA256,filepath.Base(folder),p.Python,dependencyID(p),checks,"not_established"},nil
}
func Apply(ctx context.Context,p Plan,approved,uvHash,lockHash string,runner Runner)(Receipt,error){
 lock,rows,e:=validateApproval(p,approved,uvHash,lockHash);if e!=nil{return Receipt{},e}
 if e=os.Mkdir(p.State,0700);e!=nil&&!os.IsExist(e){return Receipt{},e}
 actual,e:=statePath(p.State);if e!=nil||actual!=p.State{return Receipt{},errors.New("state path changed")}
 release,e:=acquireState(p.State);if e!=nil{return Receipt{},e};defer release()
 previous,e:=readActive(p.State);if e!=nil{return Receipt{},e}
 var result Receipt
 if previous!=nil&&previous.DependencySHA256==dependencyID(p){
  result,e=requalify(ctx,p,*previous,uvHash,rows,runner)
 }else{result,e=installEnvironment(ctx,p,uvHash,lock,rows,runner)}
 if e!=nil{return Receipt{},e}
 if e=publish(p.State,result);e!=nil{return Receipt{},e}
 return result,nil
}
