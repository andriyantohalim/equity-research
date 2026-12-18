package manager
import("context";"os";"path/filepath";"strings";"testing")
func TestStrictLock(t *testing.T){
 h:=strings.Repeat("a",64)
 good:="numpy==2.5.5 --hash=sha256:"+h+"\n"
 if row,e:=ParseLock([]byte(good));e!=nil||row["numpy"]!="2.5.5"{t.Fatal(row,e)}
 for _,bad:=range []string{"numpy>=1","--index-url https://evil.test","numpy @ https://evil.test/x","numpy==2.5.5",good+good,good+"-r other.txt","numpy==2.5.5 --hash=sha256:"+h+" ; os_name=='nt'"}{if _,e:=ParseLock([]byte(bad));e==nil{t.Fatal("accepted",bad)}}
}
func TestApprovalBeforeWrites(t *testing.T){
 root,_:=filepath.EvalSymlinks(t.TempDir());state:=filepath.Join(root,"state")
 p:=Plan{Provider:"uv",State:state}
 runner:=runnerFunc(func(context.Context,string,[]string,[]string,string)(string,error){t.Fatal("unapproved subprocess");return "",nil})
 if _,e:=Apply(context.Background(),p,"wrong","","",runner);e==nil{t.Fatal("unapproved plan")}
 if _,e:=os.Stat(state);!os.IsNotExist(e){t.Fatal("state was created")}
}
