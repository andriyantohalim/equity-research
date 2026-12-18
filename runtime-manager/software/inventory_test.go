package software
import("encoding/json";"os";"path/filepath";"strings";"testing")
func TestMarketplaceInventory(t *testing.T){
 src,h:=fixture(t,"tool.txt");root,_:=filepath.EvalSymlinks(t.TempDir());p,e:=PlanArchive("sdk","1",src,h,filepath.Join(root,"state"));if e!=nil{t.Fatal(e)}
 receipt,e:=ApplyArchive(p,p.Digest());if e!=nil{t.Fatal(e)}
 second,e:=PlanArchive("sdk","1",src,h,filepath.Join(root,"state2"));if e!=nil{t.Fatal(e)}
 secondReceipt,e:=ApplyArchive(second,second.Digest());if e!=nil{t.Fatal(e)}
 alias:=InventoryRequest{Archives:[]ArchiveEntry{{"firmware","copilot",p,receipt},{"firmware","openai",p,receipt}}};if _,e=InventoryOf(alias);e==nil{t.Fatal("cross-instance alias accepted")}
 input:=InventoryRequest{Archives:[]ArchiveEntry{{"firmware","copilot",p,receipt},{"firmware","openai",second,secondReceipt}}}
 result,e:=InventoryOf(input);if e!=nil||len(result.Rows)!=2||result.SharedWritableState||result.Rows[0].Status!="content_verified_candidate"{t.Fatal(result,e)}
 data,_:=json.Marshal(result);if strings.Contains(string(data),root)||strings.Contains(string(data),src){t.Fatal("absolute path leaked")}
 if e=os.Remove(filepath.Join(p.State,receipt.Directory,"tool.txt"));e!=nil{t.Fatal(e)}
 result,e=InventoryOf(input);if e!=nil||result.Rows[0].Status!="blocked"{t.Fatal(result,e)}
 input.Archives=append(input.Archives,input.Archives[0]);if _,e=InventoryOf(input);e==nil{t.Fatal("duplicate instance accepted")}
}

func TestMarketplaceInventoryRejectsNestedState(t *testing.T){
 src,h:=fixture(t,"tool.txt");root,_:=filepath.EvalSymlinks(t.TempDir());p,e:=PlanArchive("sdk","1",src,h,filepath.Join(root,"state"));if e!=nil{t.Fatal(e)}
 r,e:=ApplyArchive(p,p.Digest());if e!=nil{t.Fatal(e)}
 nested,e:=PlanArchive("sdk","1",src,h,filepath.Join(p.State,"nested"));if e!=nil{t.Fatal(e)}
 nr,e:=ApplyArchive(nested,nested.Digest());if e!=nil{t.Fatal(e)}
 if _,e=InventoryOf(InventoryRequest{Archives:[]ArchiveEntry{{"firmware","openai",p,r},{"firmware","copilot",nested,nr}}});e==nil{t.Fatal("overlapping state accepted")}
}
