package manager
import("encoding/json";"os";"path/filepath";"testing")
func TestReviewedCatalog(t *testing.T){
 path,e:=filepath.Abs("../../catalog/uv.json");if e!=nil{t.Fatal(e)}
 data,e:=os.ReadFile(path);if e!=nil{t.Fatal(e)}
 c,e:=DecodeUVCatalog(data);if e!=nil||len(c.Assets)!=6{t.Fatal(c,e)}
 state:=filepath.Join(t.TempDir(),"state")
 p,e:=PlanBootstrap(path,Digest(data),state);if e!=nil||p.Asset.Name!=uvNames[platform()]{t.Fatal(p,e)}
 if _,e=os.Stat(state);!os.IsNotExist(e){t.Fatal("planning wrote state")}
 if _,e=PlanBootstrap(path,"bad",state);e==nil{t.Fatal("unreviewed catalog accepted")}
 a:=c.Assets[platform()];a.Name="../evil.zip";c.Assets[platform()]=a
 bad,_:=json.Marshal(c);if _,e=DecodeUVCatalog(bad);e==nil{t.Fatal("unexpected artifact accepted")}
}
