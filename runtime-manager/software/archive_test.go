package software
import("archive/zip";"os";"path/filepath";"strings";"testing")
func fixture(t *testing.T,name string)(string,string){t.Helper();path:=filepath.Join(t.TempDir(),"fixture.zip");f,e:=os.Create(path);if e!=nil{t.Fatal(e)};z:=zip.NewWriter(f);w,e:=z.Create(name);if e!=nil{t.Fatal(e)};w.Write([]byte("fixture"));if e=z.Close();e!=nil{t.Fatal(e)};f.Close();h,e:=hashFile(path,MaxArchive);if e!=nil{t.Fatal(e)};return path,h}
func TestArchiveInstallAndDenial(t *testing.T){
 source,h:=fixture(t,"bin/tool.txt");root,_:=filepath.EvalSymlinks(t.TempDir());state:=filepath.Join(root,"software")
 p,e:=PlanArchive("fixture","1.0",source,h,state);if e!=nil{t.Fatal(e)}
 if _,e=ApplyArchive(p,"wrong");e==nil{t.Fatal("approval bypass")}
 if _,e=os.Stat(state);!os.IsNotExist(e){t.Fatal("planning/denial wrote state")}
 r,e:=ApplyArchive(p,p.Digest());if e!=nil{t.Fatal(e)}
 if e=VerifyArchive(p,r);e!=nil{t.Fatal(e)}
 if _,e=ApplyArchive(p,p.Digest());e==nil{t.Fatal("overwrite allowed")}
 if e=os.WriteFile(filepath.Join(state,r.Directory,"bin","tool.txt"),[]byte("changed"),0600);e!=nil{t.Fatal(e)}
 if VerifyArchive(p,r)==nil{t.Fatal("tampering accepted")}
}
func TestArchiveRejectsTraversalAndWrongHash(t *testing.T){
 for _,name:=range []string{"../escape","bin/CON.txt","bin/../file","/absolute","a\\b"}{
  src,h:=fixture(t,name);if _,e:=PlanArchive("x","1",src,h,filepath.Join(t.TempDir(),"state"));e==nil{t.Fatal("accepted",name)}
 }
 src,_:=fixture(t,"file");if _,e:=PlanArchive("x","1",src,strings.Repeat("0",64),filepath.Join(t.TempDir(),"state"));e==nil{t.Fatal("wrong digest accepted")}
}

func TestArchiveReceiptRejectsEmptyAndMissingInventory(t *testing.T){
 src,h:=fixture(t,"tool.txt");root,_:=filepath.EvalSymlinks(t.TempDir());p,e:=PlanArchive("fixture","1",src,h,filepath.Join(root,"state"));if e!=nil{t.Fatal(e)}
 receipt,e:=ApplyArchive(p,p.Digest());if e!=nil{t.Fatal(e)}
 empty:=p;empty.Members=nil
 forged:=receipt;forged.Members=nil;forged.PlanSHA256=empty.Digest();forged.Directory="archive-"+empty.Digest()
 if e=os.Mkdir(filepath.Join(p.State,forged.Directory),0700);e!=nil{t.Fatal(e)}
 if VerifyArchive(empty,forged)==nil{t.Fatal("empty receipt accepted")}
 if e=os.Remove(filepath.Join(p.State,receipt.Directory,"tool.txt"));e!=nil{t.Fatal(e)}
 if VerifyArchive(p,receipt)==nil{t.Fatal("missing member accepted")}
}
