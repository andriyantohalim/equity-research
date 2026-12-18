package manager

import(
 "archive/tar"
 "archive/zip"
 "bytes"
 "compress/gzip"
 "context"
 "errors"
 "io"
 "net/http"
 "os"
 "path/filepath"
 "strings"
 "time"
)
type Download func(context.Context,string,int64)([]byte,error)
func OfficialDownload(ctx context.Context,url string,size int64)([]byte,error){
 if size<=0||size>64<<20||!strings.HasPrefix(url,"https://github.com/astral-sh/uv/releases/download/"){return nil,errors.New("unsupported download")}
 client:=&http.Client{Timeout:3*time.Minute,CheckRedirect:func(req *http.Request,via []*http.Request)error{
  host:=req.URL.Hostname()
  if len(via)>5||req.URL.Scheme!="https"||req.URL.User!=nil||req.URL.Port()!=""||(host!="github.com"&&host!="release-assets.githubusercontent.com"&&host!="objects.githubusercontent.com"){return errors.New("untrusted release redirect")};return nil
 }}
 req,e:=http.NewRequestWithContext(ctx,http.MethodGet,url,nil);if e!=nil{return nil,e}
 req.Header.Set("Accept-Encoding","identity")
 resp,e:=client.Do(req);if e!=nil{return nil,e};defer resp.Body.Close()
 if resp.StatusCode!=http.StatusOK||(resp.ContentLength>=0&&resp.ContentLength!=size){return nil,errors.New("unexpected release response")}
 b,e:=io.ReadAll(io.LimitReader(resp.Body,size+1));if e!=nil||int64(len(b))!=size{return nil,errors.New("release size mismatch")}
 return b,nil
}
func extractUV(p BootstrapPlan,b []byte)([]byte,error){
 if int64(len(b))!=p.Asset.Bytes||Digest(b)!=p.Asset.SHA256{return nil,errors.New("release archive digest mismatch")}
 var result []byte
 name:="uv";prefix:=strings.TrimSuffix(strings.TrimSuffix(p.Asset.Name,".tar.gz"),".zip")
 if strings.HasPrefix(p.Platform,"windows/"){name="uv.exe"}
 match:=func(path string)bool{return path==name||path==prefix+"/"+name}
 take:=func(r io.Reader,size int64)error{
  if result!=nil||size<=0||size>128<<20{return errors.New("ambiguous or oversized uv executable")}
  data,e:=io.ReadAll(io.LimitReader(r,size+1));if e!=nil||int64(len(data))!=size{return errors.New("invalid executable member")};result=data;return nil
 }
 if strings.HasSuffix(p.Asset.Name,".zip"){
  z,e:=zip.NewReader(bytes.NewReader(b),int64(len(b)));if e!=nil{return nil,e}
  if len(z.File)>64{return nil,errors.New("unexpected archive inventory")}
  for _,f:=range z.File{if !match(f.Name){continue};if !f.Mode().IsRegular(){return nil,errors.New("nonregular executable")};r,e:=f.Open();if e!=nil{return nil,e};e=take(r,int64(f.UncompressedSize64));r.Close();if e!=nil{return nil,e}}
 }else{
  gz,e:=gzip.NewReader(bytes.NewReader(b));if e!=nil{return nil,e};defer gz.Close()
  tr:=tar.NewReader(io.LimitReader(gz,256<<20));count:=0
  for{h,e:=tr.Next();if e==io.EOF{break};if e!=nil{return nil,e};count++;if count>64||h.Size>128<<20{return nil,errors.New("unexpected archive inventory")};if !match(h.Name){continue};if h.Typeflag!=tar.TypeReg{return nil,errors.New("nonregular executable")};if e=take(tr,h.Size);e!=nil{return nil,e}}
 }
 if len(result)==0{return nil,errors.New("uv executable not found")};return result,nil
}
func cacheBytes(path string,data []byte,mode os.FileMode)error{
 if i,e:=os.Lstat(path);e==nil{if !i.Mode().IsRegular(){return errors.New("unsafe cache file")};b,e:=readBounded(path,int64(len(data)));if e!=nil||Digest(b)!=Digest(data){return errors.New("cached file changed")};return nil}else if !os.IsNotExist(e){return e}
 f,e:=os.CreateTemp(filepath.Dir(path),".bootstrap-");if e!=nil{return e};name:=f.Name();defer os.Remove(name)
 if e=f.Chmod(mode);e!=nil{f.Close();return e};if _,e=f.Write(data);e!=nil{f.Close();return e};if e=f.Sync();e!=nil{f.Close();return e};if e=f.Close();e!=nil{return e}
 return os.Rename(name,path)
}
type BootstrapReceipt struct{Status,PlanSHA256,ArchiveSHA256,Version,Platform string; UV Input; HostAcceptance string}
func AcquireBootstrap(ctx context.Context,p BootstrapPlan,approved string,download Download)(BootstrapReceipt,error){
 var out BootstrapReceipt
 if approved!=p.ID(){return out,errors.New("exact bootstrap plan approval required")}
 now,e:=PlanBootstrap(p.Catalog.Path,p.Catalog.SHA256,p.State);if e!=nil||now.ID()!=p.ID(){return out,errors.New("bootstrap plan changed")}
 if e=os.Mkdir(p.State,0700);e!=nil&&!os.IsExist(e){return out,e}
 root,e:=statePath(p.State);if e!=nil||root!=p.State{return out,errors.New("state path changed")}
 unlock,e:=acquireState(root);if e!=nil{return out,e};defer unlock()
 cache,e:=safeChild(root,"bootstrap");if e!=nil{return out,e}
 archive:=filepath.Join(cache,p.Asset.SHA256+".archive")
 var b []byte
 if i,e:=os.Lstat(archive);e==nil{if !i.Mode().IsRegular(){return out,errors.New("unsafe cached archive")};b,e=readBounded(archive,p.Asset.Bytes);if e!=nil{return out,e}}else if os.IsNotExist(e){b,e=download(ctx,p.URL,p.Asset.Bytes);if e!=nil{return out,e}}else{return out,e}
 exe,e:=extractUV(p,b);if e!=nil{return out,e}
 if e=cacheBytes(archive,b,0600);e!=nil{return out,e}
 h:=Digest(exe);name:="uv-"+h;if strings.HasPrefix(p.Platform,"windows/"){name+=".exe"}
 path:=filepath.Join(cache,name);if e=cacheBytes(path,exe,0700);e!=nil{return out,e}
 return BootstrapReceipt{"verified_archive_extracted_candidate",p.ID(),p.Asset.SHA256,p.Version,p.Platform,Input{path,h},"not_established"},nil
}
