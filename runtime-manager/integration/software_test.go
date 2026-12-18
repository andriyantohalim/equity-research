package integration
import("archive/zip";"crypto/sha256";"encoding/hex";"encoding/json";"os";"os/exec";"path/filepath";"runtime";"strings";"testing")
func TestSoftwareManagerArchiveSubprocess(t *testing.T){
 root,e:=filepath.Abs("..");if e!=nil{t.Fatal(e)}
 tmp:=t.TempDir();name:="software-manager";if runtime.GOOS=="windows"{name+=".exe"}
 bin:=filepath.Join(tmp,name);cmd:=exec.Command("go","build","-trimpath","-o",bin,"./cmd/software-manager");cmd.Dir=root
 if out,e:=cmd.CombinedOutput();e!=nil{t.Fatalf("build: %v %s",e,out)}
 archive:=filepath.Join(tmp,"tool.zip");f,e:=os.Create(archive);if e!=nil{t.Fatal(e)};z:=zip.NewWriter(f);w,e:=z.Create("bin/tool.txt");if e!=nil{t.Fatal(e)};w.Write([]byte("fixture"));if e=z.Close();e!=nil{t.Fatal(e)};f.Close()
 data,e:=os.ReadFile(archive);if e!=nil{t.Fatal(e)};h:=sha256.Sum256(data)
 state:=filepath.Join(tmp,"state");request:=filepath.Join(tmp,"request.json")
 input,_:=json.Marshal(map[string]string{"ID":"fixture","Version":"1.0","Source":archive,"SHA256":hex.EncodeToString(h[:]),"State":state})
 if e=os.WriteFile(request,input,0600);e!=nil{t.Fatal(e)}
 cmd=exec.Command(bin,"archive-plan","--request",request);out,e:=cmd.Output();if e!=nil{t.Fatal(e)}
 var row map[string]any;if json.Unmarshal(out,&row)!=nil||row["installation_performed"]!=false||row["plan_sha256"]==nil{t.Fatal(string(out))}
 cmd=exec.Command(bin,"archive-install","--request",request);cmd.Stdin=strings.NewReader("APPROVE "+row["plan_sha256"].(string)+"\n")
 if out,e=cmd.CombinedOutput();e==nil{t.Fatal("noninteractive install accepted",string(out))}
 if _,e=os.Stat(state);!os.IsNotExist(e){t.Fatal("planning or declined install created state")}
}
