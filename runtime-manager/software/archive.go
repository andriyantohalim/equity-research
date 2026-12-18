// Package software implements explicit, local engineering runtime operations.
// It does not accept arbitrary shell commands or grant host/driver permissions.
package software

import (
 "archive/zip"
 "crypto/sha256"
 "encoding/hex"
 "encoding/json"
 "errors"
 "fmt"
 "io"
 "os"
 "path/filepath"
 "regexp"
 "runtime"
 "strings"
)

const MaxArchive = 256 << 20
const maxExpanded = 1 << 30
const maxMembers = 4096
var token = regexp.MustCompile("^[A-Za-z0-9][A-Za-z0-9._+-]{0,79}$")
var digestRE = regexp.MustCompile("^[a-f0-9]{64}$")
var segment = regexp.MustCompile("^[A-Za-z0-9_ .+-][A-Za-z0-9_ .+-]{0,127}$")
func Digest(b []byte)string{h:=sha256.Sum256(b);return hex.EncodeToString(h[:])}
func objectID(v any)string{b,_:=json.Marshal(v);return Digest(b)}
func hashFile(path string,limit int64)(string,error){
 i,e:=os.Lstat(path);if e!=nil||!i.Mode().IsRegular()||i.Size()>limit{return "",errors.New("bounded regular file required")}
 f,e:=os.Open(path);if e!=nil{return "",e};defer f.Close()
 h:=sha256.New();n,e:=io.Copy(h,io.LimitReader(f,limit+1));if e!=nil||n>limit||n!=i.Size(){return "",errors.New("file changed or exceeds limit")}
 return hex.EncodeToString(h.Sum(nil)),nil
}
func absFile(path string)(string,error){
 if !filepath.IsAbs(path){return "",errors.New("absolute path required")}
 p,e:=filepath.EvalSymlinks(path);if e!=nil{return "",e}
 if i,e:=os.Lstat(p);e!=nil||!i.Mode().IsRegular(){return "",errors.New("regular file required")}
 return p,nil
}
func rootPath(path string)(string,error){
 if !filepath.IsAbs(path){return "",errors.New("absolute dedicated state path required")}
 path=filepath.Clean(path);parent,e:=filepath.EvalSymlinks(filepath.Dir(path));if e!=nil{return "",e}
 if parent==path{return "",errors.New("filesystem root prohibited")}
 p:=filepath.Join(parent,filepath.Base(path));if i,e:=os.Lstat(p);e==nil{if !i.IsDir()||i.Mode()&os.ModeSymlink!=0{return "",errors.New("unsafe state directory")}}else if !os.IsNotExist(e){return "",e}
 return p,nil
}
func child(root,name string)(string,error){
 p:=filepath.Join(root,name);if e:=os.Mkdir(p,0700);e!=nil&&!os.IsExist(e){return "",e}
 i,e:=os.Lstat(p);if e!=nil||!i.IsDir()||i.Mode()&os.ModeSymlink!=0{return "",errors.New("unsafe directory")}
 return p,nil
}
func inside(root,path string)bool{rel,e:=filepath.Rel(root,path);return e==nil&&rel!=".."&&!strings.HasPrefix(rel,".."+string(filepath.Separator))}
func safeName(name string)bool{
 if name==""||len(name)>512||strings.ContainsAny(name,"\\:")||strings.HasPrefix(name,"/"){return false}
 for _,s:=range strings.Split(name,"/"){
  if !segment.MatchString(s)||s=="."||s==".."||strings.TrimRight(s,". ")!=s{return false}
  prefix:=strings.ToUpper(strings.Split(s,".")[0])
  if prefix=="CON"||prefix=="PRN"||prefix=="AUX"||prefix=="NUL"||regexp.MustCompile("^(COM|LPT)[0-9]$").MatchString(prefix){return false}
 }
 return true
}
type Member struct{Name,SHA256 string; Bytes int64; Executable bool}
type ArchivePlan struct{Schema int; ID,Version,Platform,Archive,ArchiveSHA256,State string; Members []Member}
func(p ArchivePlan)Digest()string{return objectID(p)}
type ArchiveReceipt struct{Schema int; Status,PlanSHA256,ID,Version,Platform,Directory,ArchiveSHA256 string; Members []Member}
func inventory(z *zip.ReadCloser)([]Member,error){
 if len(z.File)==0||len(z.File)>maxMembers{return nil,errors.New("invalid archive inventory")}
 rows:=[]Member{};names:=map[string]bool{};paths:=map[string]string{};var total uint64
 for _,f:=range z.File{
  n:=strings.TrimSuffix(f.Name,"/");if !safeName(n)||f.Mode()&os.ModeSymlink!=0||(!f.Mode().IsRegular()&&!f.FileInfo().IsDir()){return nil,errors.New("unsafe archive member")}
  key:=strings.ToLower(n);if _,ok:=names[key];ok{return nil,errors.New("duplicate archive member")};names[key]=f.FileInfo().IsDir()
  for parent:=n;parent!=".";parent=filepath.ToSlash(filepath.Dir(parent)){k:=strings.ToLower(parent);if old,ok:=paths[k];ok&&old!=parent{return nil,errors.New("case-colliding archive paths")};paths[k]=parent}
  if f.FileInfo().IsDir(){continue}
  if f.UncompressedSize64>128<<20||total+f.UncompressedSize64>maxExpanded{return nil,errors.New("expanded archive too large")};total+=f.UncompressedSize64
  r,e:=f.Open();if e!=nil{return nil,e};h:=sha256.New();count,e:=io.Copy(h,io.LimitReader(r,int64(f.UncompressedSize64)+1));r.Close()
  if e!=nil||count!=int64(f.UncompressedSize64){return nil,errors.New("archive member integrity failed")}
  rows=append(rows,Member{n,hex.EncodeToString(h.Sum(nil)),count,f.Mode()&0111!=0})
 }
 for _,m:=range rows{
  for parent:=filepath.ToSlash(filepath.Dir(m.Name));parent!=".";parent=filepath.ToSlash(filepath.Dir(parent)){
   if isdir,ok:=names[strings.ToLower(parent)];ok&&!isdir{return nil,errors.New("file/directory collision")}
  }
 }
 if len(rows)==0{return nil,errors.New("empty archive")}
 return rows,nil
}
func PlanArchive(id,version,source,expected,state string)(ArchivePlan,error){
 var p ArchivePlan
 if !token.MatchString(id)||!token.MatchString(version)||!digestRE.MatchString(expected){return p,errors.New("reviewed identity and SHA-256 required")}
 src,e:=absFile(source);if e!=nil{return p,e}
 root,e:=rootPath(state);if e!=nil||inside(root,src){return p,errors.New("separate source and dedicated state required")}
 actual,e:=hashFile(src,MaxArchive);if e!=nil||actual!=expected{return p,errors.New("archive checksum mismatch")}
 z,e:=zip.OpenReader(src);if e!=nil{return p,e};defer z.Close()
 members,e:=inventory(z);if e!=nil{return p,e}
 return ArchivePlan{1,id,version,runtime.GOOS+"/"+runtime.GOARCH,src,expected,root,members},nil
}
func VerifyArchive(p ArchivePlan,r ArchiveReceipt)error{
 if e:=validateArchivePlan(p);e!=nil{return e}
 root,e:=rootPath(p.State);if e!=nil||root!=p.State||r.PlanSHA256!=p.Digest()||r.Directory!="archive-"+p.Digest()||r.Status!="installed_candidate"||r.Schema!=1||r.ID!=p.ID||r.Version!=p.Version||r.Platform!=p.Platform||r.ArchiveSHA256!=p.ArchiveSHA256||objectID(r.Members)!=objectID(p.Members){return errors.New("receipt mismatch")}
 if i,e:=os.Lstat(root);e!=nil||!i.IsDir(){return errors.New("state missing")}
 dir:=filepath.Join(root,r.Directory)
 i,e:=os.Lstat(dir);if e!=nil||!i.IsDir()||i.Mode()&os.ModeSymlink!=0{return errors.New("unsafe installed directory")}
 return verifyMembers(dir,p.Members)
}
func validateArchivePlan(p ArchivePlan)error{
 if p.Schema!=1||!token.MatchString(p.ID)||!token.MatchString(p.Version)||p.Platform!=runtime.GOOS+"/"+runtime.GOARCH||!digestRE.MatchString(p.ArchiveSHA256)||!filepath.IsAbs(p.Archive)||len(p.Members)==0||len(p.Members)>maxMembers{return errors.New("invalid archive plan")}
 seen:=map[string]bool{};var total int64
 for _,m:=range p.Members{
  key:=strings.ToLower(m.Name)
  if !safeName(m.Name)||!digestRE.MatchString(m.SHA256)||m.Bytes<0||m.Bytes>128<<20||seen[key]{return errors.New("invalid archive member plan")};seen[key]=true;total+=m.Bytes
  if total>maxExpanded{return errors.New("expanded inventory exceeds limit")}
 }
 return nil
}
func verifyMembers(dir string,members []Member)error{
 want:=map[string]Member{};for _,m:=range members{want[m.Name]=m}
 e:=filepath.WalkDir(dir,func(path string,d os.DirEntry,err error)error{
  if err!=nil{return err};if path==dir{return nil}
  rel,_:=filepath.Rel(dir,path);rel=filepath.ToSlash(rel)
  if d.Type()&os.ModeSymlink!=0{return errors.New("symlink in installed archive")}
  if d.IsDir(){return nil}
  m,ok:=want[rel];if !ok{return errors.New("unexpected file")}
  h,e:=hashFile(path,m.Bytes);if e!=nil||h!=m.SHA256{return errors.New("installed member changed")}
  if runtime.GOOS!="windows"{i,e:=d.Info();if e!=nil||(i.Mode()&0111!=0)!=m.Executable{return errors.New("executable mode changed")}}
  delete(want,rel);return nil
 })
 if e!=nil{return e};if len(want)!=0{return errors.New("installed member missing")};return nil
}
func ApplyArchive(p ArchivePlan,approval string)(ArchiveReceipt,error){
 var r ArchiveReceipt
 if approval!=p.Digest(){return r,errors.New("exact plan approval required")}
 current,e:=PlanArchive(p.ID,p.Version,p.Archive,p.ArchiveSHA256,p.State);if e!=nil||current.Digest()!=p.Digest(){return r,errors.New("archive plan changed")}
 if e=os.Mkdir(p.State,0700);e!=nil&&!os.IsExist(e){return r,e}
 root,e:=rootPath(p.State);if e!=nil||root!=p.State{return r,errors.New("state changed")}
 lock:=filepath.Join(root,"software-install.lock");if e=os.Mkdir(lock,0700);e!=nil{return r,errors.New("installation locked")};defer os.Remove(lock)
 dir:="archive-"+p.Digest();dest:=filepath.Join(root,dir)
 if _,e=os.Lstat(dest);!os.IsNotExist(e){return r,errors.New("destination exists; verify or choose fresh state")}
 temp,e:=os.MkdirTemp(root,".archive-stage-");if e!=nil{return r,e};defer os.RemoveAll(temp)
 z,e:=zip.OpenReader(p.Archive);if e!=nil{return r,e};defer z.Close()
 byName:=map[string]Member{};for _,m:=range p.Members{byName[m.Name]=m}
 for _,f:=range z.File{
  if f.FileInfo().IsDir(){continue}
  m,ok:=byName[f.Name];if !ok{return r,errors.New("archive changed")}
  dst:=filepath.Join(temp,filepath.FromSlash(m.Name));if !inside(temp,dst){return r,errors.New("escaped stage")}
  if e=os.MkdirAll(filepath.Dir(dst),0700);e!=nil{return r,e}
  rd,e:=f.Open();if e!=nil{return r,e}
  mode:=os.FileMode(0600);if m.Executable{mode=0700}
  wr,e:=os.OpenFile(dst,os.O_WRONLY|os.O_CREATE|os.O_EXCL,mode);if e!=nil{rd.Close();return r,e}
  h:=sha256.New();n,e:=io.Copy(io.MultiWriter(wr,h),io.LimitReader(rd,m.Bytes+1));rd.Close();ce:=wr.Close()
  if e!=nil||ce!=nil||n!=m.Bytes||hex.EncodeToString(h.Sum(nil))!=m.SHA256{return r,errors.New("archive changed during extraction")}
  delete(byName,m.Name)
 }
 if len(byName)!=0{return r,errors.New("archive incomplete")}
 if h,e:=hashFile(p.Archive,MaxArchive);e!=nil||h!=p.ArchiveSHA256{return r,errors.New("archive changed")}
 if e=verifyMembers(temp,p.Members);e!=nil{return r,e}
 if _,e=os.Lstat(dest);!os.IsNotExist(e){return r,errors.New("destination changed")}
 if e=os.Rename(temp,dest);e!=nil{return r,e}
 r=ArchiveReceipt{1,"installed_candidate",p.Digest(),p.ID,p.Version,p.Platform,dir,p.ArchiveSHA256,p.Members}
 if e=VerifyArchive(p,r);e!=nil{return ArchiveReceipt{},fmt.Errorf("verification blocked: %w",e)}
 return r,nil
}
