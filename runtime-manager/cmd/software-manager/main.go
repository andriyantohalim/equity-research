// Operator-controlled engineering provider CLI. Never exposed as an agent tool.
package main
import(
 "context"
 "encoding/json"
 "errors"
 "flag"
 "fmt"
 "io"
 "os"
 "path/filepath"
 "equityresearch/runtime-manager/internal/manager"
 "equityresearch/runtime-manager/software"
)
type archiveRequest struct{ID,Version,Source,SHA256,State string}
type sdkRequest struct{Plan software.ArchivePlan;Receipt software.ArchiveReceipt;Tools []software.ToolRequirement}
func request[T any](path string)(T,error){
 var row T
 if !filepath.IsAbs(path){return row,errors.New("absolute request path required")}
 i,e:=os.Lstat(path);if e!=nil||!i.Mode().IsRegular()||i.Size()>4<<20{return row,errors.New("bounded regular JSON request required")}
 f,e:=os.Open(path);if e!=nil{return row,e};defer f.Close()
 d:=json.NewDecoder(io.LimitReader(f,4<<20));d.DisallowUnknownFields()
 if e=d.Decode(&row);e!=nil{return row,e};var more any;if d.Decode(&more)!=io.EOF{return row,errors.New("trailing request data")}
 return row,nil
}
func emit(w io.Writer,v any)error{d:=json.NewEncoder(w);d.SetIndent("","  ");return d.Encode(v)}
func confirm(in *os.File,errout io.Writer,action,id string,p any)error{
 approval:=software.Digest([]byte(action+":"+id))
 if e:=emit(errout,map[string]any{"action":action,"plan":p,"plan_sha256":id,"approval_sha256":approval});e!=nil{return e}
 if !manager.IsTerminal(in){return errors.New("interactive operator confirmation required")}
 return manager.Confirm(in,errout,approval)
}
func run(args []string,in *os.File,out,errout io.Writer)error{
 if len(args)==1&&args[0]=="version"{return emit(out,map[string]string{"sdk":"engineering-provider-candidate","version":"0.2.0","release":"not_qualified"})}
 if len(args)==1&&args[0]=="usb-list"{r,e:=software.ObserveLinuxUSB();if e!=nil{return e};return emit(out,r)}
 if len(args)<1{return errors.New("specify a software-manager operation")}
 action:=args[0]
 f:=flag.NewFlagSet(action,flag.ContinueOnError);f.SetOutput(errout);path:=f.String("request","","explicit JSON request file")
 if f.Parse(args[1:])!=nil||f.NArg()!=0||*path==""{return errors.New("--request FILE required")}
 ctx:=context.Background();runner:=software.BoundedRunner{}
 switch action{
 case "archive-plan","archive-install":
  r,e:=request[archiveRequest](*path);if e!=nil{return e}
  p,e:=software.PlanArchive(r.ID,r.Version,r.Source,r.SHA256,r.State);if e!=nil{return e}
  if action=="archive-plan"{return emit(out,map[string]any{"plan":p,"plan_sha256":p.Digest(),"installation_performed":false})}
  if e=confirm(in,errout,action,p.Digest(),p);e!=nil{return e}
  receipt,e:=software.ApplyArchive(p,p.Digest());if e!=nil{return e};return emit(out,receipt)
 case "archive-verify":
  r,e:=request[sdkRequest](*path);if e!=nil{return e}
  if e=software.VerifyArchive(r.Plan,r.Receipt);e!=nil{return e};return emit(out,map[string]string{"status":"content_verified_candidate","plan_sha256":r.Plan.Digest()})
 case "native-plan","native-inspect","winget-install":
  r,e:=request[software.NativeRequest](*path);if e!=nil{return e}
  p,e:=software.PlanNative(r);if e!=nil{return e}
  if action=="native-plan"{return emit(out,map[string]any{"plan":p,"plan_sha256":p.Digest()})}
  if action=="winget-install"&&r.Provider!="winget"{return errors.New("Homebrew/APT are manual-only")}
  if e=confirm(in,errout,action,p.Digest(),p);e!=nil{return e}
  if action=="native-inspect"{s,e:=software.InspectNative(ctx,p,runner);if e!=nil{return e};return emit(out,map[string]string{"status":"inspection_candidate","output":s})}
  if e=software.ApplyWinGet(ctx,p,p.Digest(),in,errout,errout);e!=nil{return e}
  return emit(out,map[string]string{"status":"installer_exit_success_unqualified"})
 case "docker-plan","docker-apply":
  r,e:=request[software.DockerRequest](*path);if e!=nil{return e};p,e:=software.PlanDocker(r);if e!=nil{return e}
  if action=="docker-plan"{return emit(out,map[string]any{"plan":p,"plan_sha256":p.Digest()})}
  if e=confirm(in,errout,action,p.Digest(),p);e!=nil{return e};s,e:=software.ApplyDocker(ctx,p,p.Digest(),runner);if e!=nil{return e}
  return emit(out,map[string]string{"status":"command_exit_success_candidate","output":s})
 case "app-plan","app-probe":
  r,e:=request[software.AppRequest](*path);if e!=nil{return e};p,e:=software.PlanApp(r);if e!=nil{return e}
  if action=="app-plan"{return emit(out,map[string]any{"plan":p,"plan_sha256":p.Digest()})}
  if e=confirm(in,errout,action,p.Digest(),p);e!=nil{return e};row,e:=software.ProbeApp(ctx,p,p.Digest(),runner);if e!=nil{return e};return emit(out,row)
 case "sdk-plan","sdk-probe":
  r,e:=request[sdkRequest](*path);if e!=nil{return e};p,e:=software.PlanSDK(r.Plan,r.Receipt,r.Tools);if e!=nil{return e}
  if action=="sdk-plan"{return emit(out,map[string]any{"plan":p,"plan_sha256":p.Digest()})}
  if e=confirm(in,errout,action,p.Digest(),p);e!=nil{return e};rows,e:=software.ProbeSDK(ctx,p,p.Digest(),runner);if e!=nil{return e};return emit(out,rows)
 case "usb-plan","usb-probe":
  r,e:=request[software.USBProbeRequest](*path);if e!=nil{return e};p,e:=software.PlanUSBProbe(r);if e!=nil{return e}
  if action=="usb-plan"{return emit(out,map[string]any{"plan":p,"plan_sha256":p.Digest()})}
  if e=confirm(in,errout,action,p.Digest(),p);e!=nil{return e};row,e:=software.ProbeUSB(ctx,p,p.Digest(),runner);if e!=nil{return e};return emit(out,row)
 case "driver-plan":
  r,e:=request[software.DriverRequest](*path);if e!=nil{return e};p,e:=software.PlanDriver(r);if e!=nil{return e};return emit(out,map[string]any{"plan":p,"plan_sha256":p.Digest()})
 case "release-assess":
  r,e:=request[software.ReleaseEvidence](*path);if e!=nil{return e};row,e:=software.AssessRelease(r);if e!=nil{return e};if e=emit(out,row);e!=nil{return e};if row.Status!="recorded_candidate"{return errors.New("release evidence incomplete")};return nil
 case "inventory":
  r,e:=request[software.InventoryRequest](*path);if e!=nil{return e};row,e:=software.InventoryOf(r);if e!=nil{return e};return emit(out,row)
 default:return errors.New("unsupported operation")
 }
}
func main(){if e:=run(os.Args[1:],os.Stdin,os.Stdout,os.Stderr);e!=nil{fmt.Fprintln(os.Stderr,"software manager blocked:",e);os.Exit(2)}}
