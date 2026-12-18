package manager
import("archive/tar";"archive/zip";"bytes";"compress/gzip";"context";"encoding/json";"os";"path/filepath";"strings";"testing")
func TestBootstrapApprovalCacheAndTampering(t *testing.T){
 data,e:=os.ReadFile("../../catalog/uv.json");if e!=nil{t.Fatal(e)}
 c,e:=DecodeUVCatalog(data);if e!=nil{t.Fatal(e)}
 var buf bytes.Buffer;name:=uvNames[platform()]
 if strings.HasSuffix(name,".zip"){z:=zip.NewWriter(&buf);w,e:=z.Create("uv.exe");if e!=nil{t.Fatal(e)};w.Write([]byte("fixture"));z.Close()}else{g:=gzip.NewWriter(&buf);z:=tar.NewWriter(g);z.WriteHeader(&tar.Header{Name:"uv",Mode:0700,Size:7,Typeflag:tar.TypeReg});z.Write([]byte("fixture"));z.Close();g.Close()}
 c.Assets[platform()]=UVAsset{name,Digest(buf.Bytes()),int64(buf.Len())}
 root,_:=filepath.EvalSymlinks(t.TempDir());catalog:=filepath.Join(root,"uv.json");b,_:=json.Marshal(c);if e=os.WriteFile(catalog,b,0600);e!=nil{t.Fatal(e)}
 state:=filepath.Join(root,"state");p,e:=PlanBootstrap(catalog,Digest(b),state);if e!=nil{t.Fatal(e)}
 calls:=0;download:=func(context.Context,string,int64)([]byte,error){calls++;return buf.Bytes(),nil}
 if _,e=AcquireBootstrap(context.Background(),p,"wrong",download);e==nil||calls!=0{t.Fatal("unapproved download")}
 if _,e=os.Stat(state);!os.IsNotExist(e){t.Fatal("denial wrote state")}
 r,e:=AcquireBootstrap(context.Background(),p,p.ID(),download);if e!=nil||r.UV.SHA256!=Digest([]byte("fixture"))||calls!=1{t.Fatal(r,e,calls)}
 if _,e=AcquireBootstrap(context.Background(),p,p.ID(),download);e!=nil||calls!=1{t.Fatal("cache not reused",e)}
 if e=os.WriteFile(r.UV.Path,[]byte("altered"),0600);e!=nil{t.Fatal(e)}
 if _,e=AcquireBootstrap(context.Background(),p,p.ID(),download);e==nil{t.Fatal("tampered cache accepted")}
}
