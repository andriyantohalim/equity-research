package software
import(
 "context"
 "encoding/json"
 "errors"
 "os"
 "path/filepath"
 "regexp"
 "runtime"
 "sort"
 "strings"
)
type USBID struct{VID,PID string}
type USBObservation struct{Schema int;Platform,Source,Status string;Devices []USBID;AccessAuthorized bool}
var usbHex=regexp.MustCompile("^[0-9a-fA-F]{4}$")
func usbIDs(rows []USBID)([]USBID,error){
 if len(rows)>4096{return nil,errors.New("USB inventory exceeds bound")}
 unique:=map[USBID]bool{};out:=[]USBID{}
 for _,r:=range rows{
  if !usbHex.MatchString(r.VID)||!usbHex.MatchString(r.PID){return nil,errors.New("invalid USB vendor/product ID")}
  r.VID=strings.ToLower(r.VID);r.PID=strings.ToLower(r.PID);if !unique[r]{unique[r]=true;out=append(out,r)}
 }
 sort.Slice(out,func(i,j int)bool{if out[i].VID==out[j].VID{return out[i].PID<out[j].PID};return out[i].VID<out[j].VID});return out,nil
}
func readUSBID(path string)(string,error){f,e:=os.Open(path);if e!=nil{return "",e};defer f.Close();b:=make([]byte,16);n,e:=f.Read(b);if n==0{return "",errors.New("USB ID unavailable")};v:=strings.TrimSpace(string(b[:n]));if !usbHex.MatchString(v){return "",errors.New("invalid USB ID")};return v,nil}
func linuxUSB(root string)(USBObservation,error){
 row:=USBObservation{Schema:1,Platform:"linux",Source:"sysfs_vid_pid",Status:"observed_candidate"}
 entries,e:=os.ReadDir(root);if e!=nil||len(entries)>4096{return row,errors.New("USB sysfs inventory unavailable")}
 rows:=[]USBID{}
 for _,entry:=range entries{
  // USB interfaces lack idVendor/idProduct; do not open serial or device nodes.
  base:=filepath.Join(root,entry.Name())
  v,e:=readUSBID(filepath.Join(base,"idVendor"));if e!=nil{continue}
  p,e:=readUSBID(filepath.Join(base,"idProduct"));if e!=nil{continue}
  rows=append(rows,USBID{v,p})
 }
 row.Devices,e=usbIDs(rows);return row,e
}
type USBProbeRequest struct{Executable,ExecutableSHA256 string}
type USBProbePlan struct{Schema int;Platform string;Request USBProbeRequest;Args []string}
func(p USBProbePlan)Digest()string{return objectID(p)}
const windowsUSBScript = "$ErrorActionPreference='Stop'; $rows=@(Get-PnpDevice -PresentOnly | ForEach-Object { if ($_.InstanceId -match '^USB\\\\VID_([0-9A-Fa-f]{4})&PID_([0-9A-Fa-f]{4})') { [pscustomobject]@{VID=$Matches[1];PID=$Matches[2]} } }); ConvertTo-Json -InputObject $rows -Compress"
func usbProbeArgs(r USBProbeRequest,platform string)(USBProbePlan,error){
 p:=USBProbePlan{1,platform,r,nil};name:=strings.ToLower(filepath.Base(r.Executable))
 if !digestRE.MatchString(r.ExecutableSHA256){return p,errors.New("reviewed inventory executable required")}
 switch platform{
 case "darwin":
  if name!="system_profiler"{return p,errors.New("system_profiler required")};p.Args=[]string{"SPUSBDataType","-json"}
 case "windows":
  if name!="powershell.exe"&&name!="pwsh.exe"{return p,errors.New("reviewed PowerShell executable required")};p.Args=[]string{"-NoLogo","-NoProfile","-NonInteractive","-Command",windowsUSBScript}
 default:return p,errors.New("native sysfs on Linux")
 };return p,nil
}
func PlanUSBProbe(r USBProbeRequest)(USBProbePlan,error){
 var p USBProbePlan
 path,e:=absFile(r.Executable);if e!=nil{return p,e};h,e:=hashFile(path,MaxArchive);if e!=nil||h!=r.ExecutableSHA256{return p,errors.New("USB probe executable changed")};r.Executable=path
 return usbProbeArgs(r,runtime.GOOS)
}
var macUSBHex=regexp.MustCompile("^0x([a-fA-F0-9]{4})(?:[ ]|$)")
func parseMacUSB(data []byte)([]USBID,error){
 if len(data)>1<<20{return nil,errors.New("USB output too large")}
 var doc map[string]any;if json.Unmarshal(data,&doc)!=nil{return nil,errors.New("invalid USB JSON")}
 if _,ok:=doc["SPUSBDataType"];!ok{return nil,errors.New("USB inventory absent")}
 rows:=[]USBID{};count:=0
 var walk func(any,int)error
 walk=func(v any,depth int)error{
  count++;if depth>32||count>20000{return errors.New("USB inventory too complex")}
  switch x:=v.(type){
  case []any:for _,child:=range x{if e:=walk(child,depth+1);e!=nil{return e}}
  case map[string]any:
   vendor,_:=x["vendor_id"].(string);product,_:=x["product_id"].(string)
   a,b:=macUSBHex.FindStringSubmatch(vendor),macUSBHex.FindStringSubmatch(product)
   if len(a)==2&&len(b)==2{rows=append(rows,USBID{a[1],b[1]})}
   if children,ok:=x["_items"];ok{return walk(children,depth+1)}
  };return nil
 }
 if e:=walk(doc["SPUSBDataType"],0);e!=nil{return nil,e};return usbIDs(rows)
}
func ProbeUSB(ctx context.Context,p USBProbePlan,approved string,runner CommandRunner)(USBObservation,error){
 row:=USBObservation{Schema:1,Platform:runtime.GOOS,Source:"native_redacted",Status:"observed_candidate"}
 if approved!=p.Digest(){return row,errors.New("approved inventory probe required")}
 current,e:=PlanUSBProbe(p.Request);if e!=nil||current.Digest()!=p.Digest(){return row,errors.New("USB probe plan changed")}
 raw,e:=runner.Run(ctx,p.Request.Executable,p.Args,commandEnv(nil));if e!=nil{return row,e}
 if runtime.GOOS=="darwin"{row.Devices,e=parseMacUSB([]byte(raw))}else{var rows []USBID;if json.Unmarshal([]byte(raw),&rows)!=nil||rows==nil{return row,errors.New("invalid Windows USB inventory")};row.Devices,e=usbIDs(rows)}
 return row,e
}
func ObserveLinuxUSB()(USBObservation,error){if runtime.GOOS!="linux"{return USBObservation{},errors.New("Linux only")};return linuxUSB("/sys/bus/usb/devices")}
type DriverRequest struct{Device USBID;Version,Installer,InstallerSHA256 string}
type DriverPlan struct{Schema int;Request DriverRequest;Platform,Status string;Required []string;AutomaticInstall bool}
func(p DriverPlan)Digest()string{return objectID(p)}
func PlanDriver(r DriverRequest)(DriverPlan,error){
 var p DriverPlan
 ids,e:=usbIDs([]USBID{r.Device});if e!=nil||!token.MatchString(r.Version)||!digestRE.MatchString(r.InstallerSHA256){return p,errors.New("exact driver/device identity required")}
 path,e:=absFile(r.Installer);if e!=nil{return p,e};h,e:=hashFile(path,MaxArchive);if e!=nil||h!=r.InstallerSHA256{return p,errors.New("driver artifact changed")};r.Installer=path;r.Device=ids[0]
 return DriverPlan{1,r,runtime.GOOS+"/"+runtime.GOARCH,"manual_review_required",[]string{"Independent vendor signature and OS compatibility verification","Operator license and privilege approval","Native driver installation and rollback instructions","Actual device permissions and functional test"},false},nil
}
