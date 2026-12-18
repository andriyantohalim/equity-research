package main
import("bytes";"encoding/json";"os";"path/filepath";"testing")
func TestReadOnlyCLI(t *testing.T){
 root,e:=filepath.Abs("../../..");if e!=nil{t.Fatal(e)}
 state:=filepath.Join(t.TempDir(),"not-created")
 args:=[]string{"plan","--manifest",filepath.Join(root,"runtime-manager","profiles","equity-research.json"),"--package",filepath.Join(root,"plugins","equity-research"),"--state",state,"--python","3.12.12"}
 var out,errout bytes.Buffer
 if code:=run(args,&out,&errout);code!=0{t.Fatal(code,errout.String())}
 var result map[string]any;if e=json.Unmarshal(out.Bytes(),&result);e!=nil||result["status"]!="plan_candidate"{t.Fatal(out.String(),e)}
 if _,e=os.Stat(state);!os.IsNotExist(e){t.Fatal("planning wrote state",e)}
 if result["installation_performed"]!=false{t.Fatal(result)}
}
