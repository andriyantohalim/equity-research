package software
import(
 "context"
 "encoding/json"
 "errors"
 "os"
 "path/filepath"
 "regexp"
 "runtime"
 "strings"
)
type DockerRequest struct{Executable,ExecutableSHA256,Endpoint,Image,Owner,Action,ContainerID string}
type DockerPlan struct{Schema int;Request DockerRequest;Platform,Name string;Args,Warnings []string}
func(p DockerPlan)Digest()string{return objectID(p)}
var imageRE=regexp.MustCompile("^[a-z0-9][a-z0-9./_-]{1,199}@sha256:[a-f0-9]{64}$")
var ownerRE=regexp.MustCompile("^[a-f0-9]{32}$")
func dockerArgs(r DockerRequest,osName string)(DockerPlan,error){
 p:=DockerPlan{Schema:1,Request:r,Platform:osName,Name:"prm-"+r.Owner}
 if !imageRE.MatchString(r.Image)||strings.Contains(r.Image,"..")||!ownerRE.MatchString(r.Owner)||!digestRE.MatchString(r.ExecutableSHA256){return p,errors.New("reviewed image digest and instance owner required")}
 if osName=="windows"{if r.Endpoint!="npipe:////./pipe/docker_engine"{return p,errors.New("local Docker named pipe required")}}else if (osName!="darwin"&&osName!="linux")||!strings.HasPrefix(r.Endpoint,"unix:///")||strings.ContainsAny(r.Endpoint,"\r\n"){return p,errors.New("local Unix socket required")}
 prefix:=[]string{"--host",r.Endpoint}
 switch r.Action{
 case "pull":
  if r.ContainerID!=""{return p,errors.New("unexpected container ID")}
  p.Args=append(prefix,"image","pull",r.Image)
 case "start":
  if r.ContainerID!=""{return p,errors.New("unexpected container ID")}
  p.Args=append(prefix,"run","--detach","--pull=never","--name",p.Name,"--label","io.plugin-runtime.owner="+r.Owner,"--network","none","--read-only","--cap-drop","ALL","--security-opt","no-new-privileges=true","--user","10001:10001","--memory","2g","--cpus","2","--pids-limit","128","--restart","no","--tmpfs","/tmp:rw,nosuid,nodev,size=128m",r.Image)
 case "inspect","stop":
  if !digestRE.MatchString(r.ContainerID){return p,errors.New("full container ID required")}
  if r.Action=="stop"{p.Args=append(prefix,"container","stop","--time","10",r.ContainerID)}else{p.Args=append(prefix,"container","inspect","--format",inspectionTemplate,r.ContainerID)}
 default:return p,errors.New("unsupported container action")
 }
 p.Warnings=[]string{"Docker daemon access is powerful. Use a reviewed local Linux daemon and image; no remote endpoints, host mounts, exposed ports, devices, privileged containers or arbitrary commands.","No Docker Desktop installation, license acceptance, automatic cleanup or image trust assertion. Start is detached and requires an explicit stop plan."}
 return p,nil
}
const inspectionTemplate = "{\"id\":{{json .Id}},\"name\":{{json .Name}},\"image\":{{json .Config.Image}},\"labels\":{{json .Config.Labels}},\"running\":{{json .State.Running}}}"
type ContainerObservation struct{ID,Name,Image string;Labels map[string]string;Running bool}
func PlanDocker(r DockerRequest)(DockerPlan,error){
 var p DockerPlan
 path,e:=absFile(r.Executable);if e!=nil{return p,e}
 name:=filepath.Base(path);if name!="docker"&&!strings.EqualFold(name,"docker.exe"){return p,errors.New("reviewed Docker CLI required")}
 h,e:=hashFile(path,MaxArchive);if e!=nil||h!=r.ExecutableSHA256{return p,errors.New("Docker executable checksum mismatch")};r.Executable=path
 p,e=dockerArgs(r,runtime.GOOS);if e!=nil{return p,e}
 if runtime.GOOS!="windows"{
  socket:=strings.TrimPrefix(r.Endpoint,"unix://");actual,e:=filepath.EvalSymlinks(socket);if e!=nil{return p,e};i,e:=os.Stat(actual);if e!=nil||i.Mode()&os.ModeSocket==0{return p,errors.New("local Docker socket not found")}
  r.Endpoint="unix://"+actual;p,e=dockerArgs(r,runtime.GOOS)
 }
 return p,e
}
func dockerRun(ctx context.Context,p DockerPlan,runner CommandRunner,args ...string)(string,error){
 return runner.Run(ctx,p.Request.Executable,append([]string{"--host",p.Request.Endpoint},args...),commandEnv(nil))
}
func inspectOwned(ctx context.Context,p DockerPlan,runner CommandRunner)(ContainerObservation,error){
 var row ContainerObservation
 out,e:=dockerRun(ctx,p,runner,"container","inspect","--format",inspectionTemplate,p.Request.ContainerID)
 if e!=nil||json.Unmarshal([]byte(out),&row)!=nil||row.ID!=p.Request.ContainerID||row.Name!="/"+p.Name||row.Image!=p.Request.Image||row.Labels["io.plugin-runtime.owner"]!=p.Request.Owner{return row,errors.New("container ownership not established")}
 return row,nil
}
func executeDocker(ctx context.Context,p DockerPlan,runner CommandRunner)(string,error){
 osType,e:=dockerRun(ctx,p,runner,"info","--format","{{.OSType}}");if e!=nil||strings.TrimSpace(osType)!="linux"{return "",errors.New("local Linux Docker daemon required")}
 switch p.Request.Action{
 case "inspect":
  row,e:=inspectOwned(ctx,p,runner);if e!=nil{return "",e};b,_:=json.Marshal(map[string]any{"container_id":row.ID,"running":row.Running,"status":"observed_candidate"});return string(b),nil
 case "stop":
  if _,e=inspectOwned(ctx,p,runner);e!=nil{return "",e}
 case "start":
  out,e:=dockerRun(ctx,p,runner,"image","inspect","--format","{{json .RepoDigests}}",p.Request.Image)
  var digests []string
  if e!=nil||json.Unmarshal([]byte(out),&digests)!=nil{return "",errors.New("reviewed image not locally present")}
  found:=false;for _,d:=range digests{if d==p.Request.Image{found=true}}
  if !found{return "",errors.New("image digest not verified")}
  volumes,e:=dockerRun(ctx,p,runner,"image","inspect","--format","{{json .Config.Volumes}}",p.Request.Image)
  var declared map[string]any
  if e!=nil||json.Unmarshal([]byte(volumes),&declared)!=nil||len(declared)!=0{return "",errors.New("image-declared volumes prohibited")}
 }
 result,e:=runner.Run(ctx,p.Request.Executable,p.Args,commandEnv(nil));if e!=nil{return "",e}
 if p.Request.Action=="start"&&!digestRE.MatchString(strings.TrimSpace(result)){return "",errors.New("unexpected container ID; inspect manually")}
 return strings.TrimSpace(result),nil
}
// ApplyDocker revalidates the exact request and runs only a fixed reviewed action.
func ApplyDocker(ctx context.Context,p DockerPlan,approval string,runner CommandRunner)(string,error){
 if approval!=p.Digest(){return "",errors.New("exact Docker plan approval required")}
 current,e:=PlanDocker(p.Request);if e!=nil||current.Digest()!=p.Digest(){return "",errors.New("Docker plan changed")}
 return executeDocker(ctx,p,runner)
}
