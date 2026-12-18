package software
import("os";"path/filepath";"strings";"testing")
func TestUSBRedactionAndDriverPlan(t *testing.T){
 root:=t.TempDir();d:=filepath.Join(root,"1-1");if e:=os.Mkdir(d,0700);e!=nil{t.Fatal(e)}
 for n,v:=range map[string]string{"idVendor":"0483\n","idProduct":"5740\n","serial":"PRIVATE"}{if e:=os.WriteFile(filepath.Join(d,n),[]byte(v),0600);e!=nil{t.Fatal(e)}}
 row,e:=linuxUSB(root);if e!=nil||len(row.Devices)!=1||row.Devices[0].VID!="0483"||row.AccessAuthorized{t.Fatal(row,e)}
 mac,e:=parseMacUSB([]byte("{\"SPUSBDataType\":[{\"vendor_id\":\"0x0483 (vendor)\",\"product_id\":\"0x5740\",\"serial_num\":\"PRIVATE\"}]}"))
 if e!=nil||len(mac)!=1||mac[0]!=row.Devices[0]{t.Fatal(mac,e)}
 w,e:=usbProbeArgs(USBProbeRequest{"powershell.exe",strings.Repeat("a",64)},"windows");if e!=nil||!strings.Contains(strings.Join(w.Args," "),"Get-PnpDevice -PresentOnly"){t.Fatal(w,e)}
 installer:=filepath.Join(root,"driver.bin");data:=[]byte("fixture");if e=os.WriteFile(installer,data,0600);e!=nil{t.Fatal(e)}
 plan,e:=PlanDriver(DriverRequest{row.Devices[0],"1.0",installer,Digest(data)});if e!=nil||plan.AutomaticInstall||plan.Status!="manual_review_required"{t.Fatal(plan,e)}
}
