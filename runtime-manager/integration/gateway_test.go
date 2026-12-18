package integration
import("encoding/json";"os";"os/exec";"path/filepath";"runtime";"strings";"testing")
func TestGatewayWithoutPythonSubprocess(t *testing.T){
 root,e:=filepath.Abs("../..");if e!=nil{t.Fatal(e)}
 tmp:=t.TempDir();name:="runtime-manager";if runtime.GOOS=="windows"{name+=".exe"}
 bin:=filepath.Join(tmp,name);build:=exec.Command("go","build","-trimpath","-o",bin,"./cmd/runtime-manager");build.Dir=filepath.Join(root,"runtime-manager")
 if out,e:=build.CombinedOutput();e!=nil{t.Fatalf("build: %v %s",e,out)}
 state:=filepath.Join(tmp,"unconfigured")
 cmd:=exec.Command(bin,"serve")
 env:=[]string{};for _,v:=range os.Environ(){k:=strings.ToUpper(strings.SplitN(v,"=",2)[0]);if k!="PATH"&&k!="PLUGIN_ROOT"&&k!="PLUGIN_DATA"{env=append(env,v)}}
 cmd.Env=append(env,"PATH=","PLUGIN_ROOT="+filepath.Join(root,"plugins","equity-research"),"PLUGIN_DATA="+state)
 cmd.Stdin=strings.NewReader("{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"initialize\",\"params\":{\"protocolVersion\":\"2025-03-26\"}}\n{\"jsonrpc\":\"2.0\",\"method\":\"notifications/initialized\"}\n{\"jsonrpc\":\"2.0\",\"id\":2,\"method\":\"tools/list\"}\n{\"jsonrpc\":\"2.0\",\"id\":3,\"method\":\"tools/call\",\"params\":{\"name\":\"setup_status\"}}\n")
 out,e:=cmd.Output();if e!=nil{t.Fatal(e)}
 lines:=strings.Split(strings.TrimSpace(string(out)),"\n");if len(lines)!=3{t.Fatal(string(out))}
 for _,line:=range lines{var row map[string]any;if json.Unmarshal([]byte(line),&row)!=nil||row["result"]==nil{t.Fatal(line)}}
 if !strings.Contains(string(out),"setup_required"){t.Fatal(string(out))}
 if _,e=os.Stat(state);!os.IsNotExist(e){t.Fatal("unconfigured gateway wrote state")}
}
