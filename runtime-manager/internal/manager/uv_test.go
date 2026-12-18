package manager
import("context";"os";"path/filepath";"strings";"testing")
type runnerFunc func(context.Context,string,[]string,[]string,string)(string,error)
func(f runnerFunc)Run(c context.Context,b string,a,e []string,d string)(string,error){return f(c,b,a,e,d)}
func TestVerifiedUVAndManagedInterpreter(t *testing.T){
 root:=t.TempDir();root,_=filepath.EvalSymlinks(root);src:=filepath.Join(root,"source-uv")
 data:=[]byte("fixture only, never executed");if e:=os.WriteFile(src,data,0700);e!=nil{t.Fatal(e)}
 p:=Plan{State:root,Python:"3.12.12",UV:Input{src,Digest(data)}}
 if _,e:=stageUV(p,strings.Repeat("0",64));e==nil{t.Fatal("wrong trust digest accepted")}
 calls:=0;runner:=runnerFunc(func(_ context.Context,bin string,args,env []string,dir string)(string,error){
  calls++
  if calls==1{if !strings.Contains(strings.Join(args," "),"python install --no-bin"){t.Fatal(args)};return "",nil}
  if calls==2{py:=filepath.Join(root,"python","interpreter");if e:=os.WriteFile(py,[]byte("fixture"),0700);e!=nil{t.Fatal(e)};return py,nil}
  return p.Python,nil
 })
 _,py,_,e:=preparePython(context.Background(),p,p.UV.SHA256,runner)
 if e!=nil||calls!=3||!within(filepath.Join(root,"python"),py){t.Fatal(py,calls,e)}
 if e=os.WriteFile(src,[]byte("changed"),0700);e!=nil{t.Fatal(e)}
 if _,e=stageUV(p,p.UV.SHA256);e==nil{t.Fatal("tampered source accepted")}
}
