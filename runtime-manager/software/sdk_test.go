package software
import("archive/zip";"context";"os";"path/filepath";"runtime";"testing")
func TestSDKArchiveBoundProbe(t *testing.T){
 root,_:=filepath.EvalSymlinks(t.TempDir());src:=filepath.Join(root,"sdk.zip");f,e:=os.Create(src);if e!=nil{t.Fatal(e)};z:=zip.NewWriter(f)
 name:="bin/arm-none-eabi-gcc";if runtime.GOOS=="windows"{name+=".exe"};header:=&zip.FileHeader{Name:name,Method:zip.Store};header.SetMode(0700)
 w,e:=z.CreateHeader(header);if e!=nil{t.Fatal(e)};w.Write([]byte("compiler fixture"));z.Close();f.Close()
 hash,_:=hashFile(src,MaxArchive);p,e:=PlanArchive("arm-sdk","1.0",src,hash,filepath.Join(root,"state"));if e!=nil{t.Fatal(e)}
 receipt,e:=ApplyArchive(p,p.Digest());if e!=nil{t.Fatal(e)}
 sdk,e:=PlanSDK(p,receipt,[]ToolRequirement{{"arm-gcc",name,"14.2.1"}});if e!=nil{t.Fatal(e)}
 calls:=0;runner:=fakeRunner(func(_ context.Context,_ string,args,_ []string)(string,error){calls++;if len(args)!=1||args[0]!="-dumpfullversion"{t.Fatal(args)};return "14.2.1\n",nil})
 rows,e:=ProbeSDK(context.Background(),sdk,sdk.Digest(),runner);if e!=nil||len(rows)!=1||calls!=1{t.Fatal(rows,e)}
 if _,e=PlanSDK(p,receipt,[]ToolRequirement{{"arm-gcc","../other","14.2.1"}});e==nil{t.Fatal("escaped SDK accepted")}
}
