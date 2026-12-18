package integration
import("encoding/json";"os";"os/exec";"path/filepath";"runtime";"testing")
func TestNativeBootstrapSubprocess(t *testing.T){
 root,e:=filepath.Abs("../..");if e!=nil{t.Fatal(e)}
 tmp:=t.TempDir();name:="runtime-manager";if runtime.GOOS=="windows"{name+=".exe"}
 bin:=filepath.Join(tmp,name)
 cmd:=exec.Command("go","build","-trimpath","-o",bin,"./cmd/runtime-manager");cmd.Dir=filepath.Join(root,"runtime-manager")
 if out,e:=cmd.CombinedOutput();e!=nil{t.Fatalf("build: %v %s",e,out)}
 // Empty PATH proves the plan executable does not invoke Python, uv, or a shell.
 state:=filepath.Join(tmp,"state")
 cmd=exec.Command(bin,"plan","--manifest",filepath.Join(root,"runtime-manager","profiles","equity-research.json"),"--package",filepath.Join(root,"plugins","equity-research"),"--state",state,"--profile","factual")
 cmd.Env=append(os.Environ(),"PATH=")
 out,e:=cmd.CombinedOutput();if e!=nil{t.Fatalf("plan: %v %s",e,out)}
 var row map[string]any;if e=json.Unmarshal(out,&row);e!=nil||row["installation_performed"]!=false{t.Fatal(string(out),e)}
 if _,e=os.Stat(state);!os.IsNotExist(e){t.Fatal("read-only plan changed filesystem")}
}
