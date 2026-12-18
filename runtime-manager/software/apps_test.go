package software
import("context";"os";"path/filepath";"testing")
func TestAppVersionProbe(t *testing.T){
 path:=filepath.Join(t.TempDir(),"cmake");data:=[]byte("fixture never executed");if e:=os.WriteFile(path,data,0700);e!=nil{t.Fatal(e)}
 p,e:=PlanApp(AppRequest{"cmake",path,Digest(data),"4.0.1"});if e!=nil{t.Fatal(e)}
 calls:=0;runner:=fakeRunner(func(_ context.Context,_ string,args,_ []string)(string,error){calls++;if len(args)!=1||args[0]!="--version"{t.Fatal(args)};return "cmake version 4.0.1\n",nil})
 if _,e=ProbeApp(context.Background(),p,"bad",runner);e==nil||calls!=0{t.Fatal("approval bypass")}
 row,e:=ProbeApp(context.Background(),p,p.Digest(),runner);if e!=nil||row.Version!="4.0.1"||calls!=1{t.Fatal(row,e)}
 if e=os.WriteFile(path,[]byte("changed"),0600);e!=nil{t.Fatal(e)}
 if _,e=ProbeApp(context.Background(),p,p.Digest(),runner);e==nil||calls!=1{t.Fatal("tampered executable probed")}
}
