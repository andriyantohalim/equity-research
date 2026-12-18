// Package manager implements the reviewed, local installation contract.
package manager

import (
 "bytes"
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

type Profile struct {
 Provider string `json:"provider"`
 Extends string `json:"extends"`
 Requirements []string `json:"requirements"`
 Qualification []string `json:"qualification"`
}
type Manifest struct {
 Schema int `json:"schema"`
 Plugin string `json:"plugin"`
 Profiles map[string]Profile `json:"profiles"`
}
type Input struct { Path string; SHA256 string }
type Plan struct {
 Schema int
 Plugin, Profile, Platform, Provider, Python, Package, State string
 Manifest Input
 Requirements []Input
 Qualification []string
 UV, Lock Input
 PackageSHA256 string
}
var ident = regexp.MustCompile("^[a-z][a-z0-9-]{0,63}$")
var pythonVersion = regexp.MustCompile("^3\\.(11|12)\\.[0-9]{1,3}$")
var digestPattern = regexp.MustCompile("^[0-9a-f]{64}$")

func Digest(b []byte) string { d:=sha256.Sum256(b);return hex.EncodeToString(d[:]) }
func (p Plan) ID() string { b,_:=json.Marshal(p);return Digest(b) }
func readBounded(path string, max int64) ([]byte,error) {
 before,e:=os.Lstat(path);if e!=nil||!before.Mode().IsRegular(){return nil,errors.New("regular file required")}
 f,e:=os.Open(path);if e!=nil{return nil,e};defer f.Close()
 info,e:=f.Stat();if e!=nil||!info.Mode().IsRegular(){return nil,errors.New("regular file required")}
 b,e:=io.ReadAll(io.LimitReader(f,max+1));if e!=nil{return nil,e};if int64(len(b))>max{return nil,errors.New("input exceeds limit")};return b,nil
}
func fileInput(path string, limit int64) (Input,error) {
 if !filepath.IsAbs(path){return Input{},errors.New("absolute input path required")}
 p,e:=filepath.EvalSymlinks(path);if e!=nil{return Input{},e}
 b,e:=readBounded(p,limit);if e!=nil{return Input{},e}
 return Input{p,Digest(b)},nil
}
func Decode(data []byte) (Manifest,error) {
 var m Manifest
 d:=json.NewDecoder(bytes.NewReader(data));d.DisallowUnknownFields()
 if e:=d.Decode(&m);e!=nil{return m,e}
 var extra any;if d.Decode(&extra)!=io.EOF{return m,errors.New("trailing manifest content")}
 if m.Schema!=1||m.Plugin!="equity-research"||len(m.Profiles)==0||len(m.Profiles)>16{return m,errors.New("unsupported manifest")}
 for name:=range m.Profiles {if !ident.MatchString(name){return m,errors.New("invalid profile name")};if _,e:=m.Resolve(name);e!=nil{return m,e}}
 return m,nil
}
func (m Manifest) Resolve(name string) (Profile,error) {
 visiting:=map[string]bool{}
 var visit func(string)(Profile,error)
 visit=func(key string)(Profile,error){
  p,ok:=m.Profiles[key];if !ok||visiting[key]{return Profile{},errors.New("missing or cyclic profile")}
  visiting[key]=true;defer delete(visiting,key)
  if p.Requirements==nil||p.Qualification==nil{return Profile{},errors.New("explicit profile arrays required")}
  if p.Provider!="none"&&p.Provider!="uv"{return Profile{},errors.New("unsupported provider")}
  if p.Extends!="" {base,e:=visit(p.Extends);if e!=nil{return p,e};if base.Provider!=p.Provider{return p,errors.New("incompatible provider inheritance")};p.Requirements=append(append([]string{},base.Requirements...),p.Requirements...);p.Qualification=append(append([]string{},base.Qualification...),p.Qualification...)}
  if p.Provider=="none"&&(len(p.Requirements)>0||len(p.Qualification)>0){return p,errors.New("invalid no-runtime profile")}
  seen:=map[string]bool{}
  for _,r:=range p.Requirements {if !allowedRequirement(r)||seen[r]{return p,errors.New("invalid or duplicate requirement")};seen[r]=true}
  seen=map[string]bool{}
  for _,q:=range p.Qualification {if (q!="analytics"&&q!="exports"&&q!="mcp")||seen[q]{return p,errors.New("invalid qualification")};seen[q]=true}
  if p.Provider=="uv"{
   has:=map[string]bool{};for _,r:=range p.Requirements{has[r]=true}
   if !seen["analytics"]||!seen["exports"]||!has["requirements-reporting.txt"]||!has["requirements-guardrails.txt"]||seen["mcp"]!=has["scripts/requirements-mcp.txt"]{return p,errors.New("full research and consistent MCP qualification required")}
  }
  return p,nil
 }
 return visit(name)
}
func allowedRequirement(s string)bool{return s=="requirements-reporting.txt"||s=="requirements-guardrails.txt"||s=="scripts/requirements-mcp.txt"}
func within(root,p string)bool{r,e:=filepath.Rel(root,p);return e==nil&&r!=".."&&!strings.HasPrefix(r,".."+string(filepath.Separator))}
func canonicalDir(path string)(string,error){if !filepath.IsAbs(path){return "",errors.New("absolute directory required")};p,e:=filepath.EvalSymlinks(path);if e!=nil{return "",e};i,e:=os.Stat(p);if e!=nil||!i.IsDir(){return "",errors.New("directory required")};return p,nil}
func statePath(path string)(string,error){
 if !filepath.IsAbs(path){return "",errors.New("absolute state path required")};path=filepath.Clean(path)
 // Existing parent must resolve without ambiguity. Do not create anything in planning.
 parent,e:=canonicalDir(filepath.Dir(path));if e!=nil{return "",e};p:=filepath.Join(parent,filepath.Base(path))
 if i,e:=os.Lstat(p);e==nil{if !i.IsDir()||i.Mode()&os.ModeSymlink!=0{return "",errors.New("unsafe state path")}}else if !os.IsNotExist(e){return "",e}
 return p,nil
}
func NewPlan(manifest,profile,pkg,state,python,uv,lock string)(Plan,error){
 var p Plan
 mi,e:=fileInput(manifest,128<<10);if e!=nil{return p,e}
 b,e:=readBounded(mi.Path,128<<10);if e!=nil||Digest(b)!=mi.SHA256{return p,errors.New("manifest changed")}
 m,e:=Decode(b);if e!=nil{return p,e};pr,e:=m.Resolve(profile);if e!=nil{return p,e}
 root,e:=canonicalDir(pkg);if e!=nil{return p,e}
 dest,e:=statePath(state);if e!=nil{return p,e};if within(root,dest)||within(dest,root){return p,errors.New("state must be separate from package")}
 p=Plan{Schema:1,Plugin:m.Plugin,Profile:profile,Provider:pr.Provider,Platform:runtime.GOOS+"/"+runtime.GOARCH,Package:root,State:dest,Manifest:mi,Qualification:pr.Qualification}
 // Bind code and policy to a deterministic content fingerprint.
 p.PackageSHA256,e=PackageDigest(root);if e!=nil{return p,e}
 if pr.Provider=="none"{return p,nil}
 if !pythonVersion.MatchString(python){return p,errors.New("exact supported Python patch version required")}
 p.Python=python
 for _,r:=range pr.Requirements{in,e:=fileInput(filepath.Join(root,filepath.FromSlash(r)),1<<20);if e!=nil||!within(root,in.Path){return p,fmt.Errorf("invalid requirement %s",r)};p.Requirements=append(p.Requirements,in)}
 // Missing operator-reviewed inputs can be planned but cannot be provisioned.
 if uv!=""{p.UV,e=fileInput(uv,128<<20);if e!=nil{return p,e}}
 if lock!=""{p.Lock,e=fileInput(lock,2<<20);if e!=nil{return p,e}}
 return p,nil
}
func platform()string{return runtime.GOOS+"/"+runtime.GOARCH}
func PackageDigest(root string)(string,error){
 // Only installed execution inputs; skip generated caches, not source.
 h:=sha256.New();count:=0
 groups:=[]string{"plugin.json",".codex-plugin","scripts","policies","schemas","skills","references","examples","assets","templates","requirements-reporting.txt","requirements-guardrails.txt","constraints","evals","com.github.copilot"}
 for _,optional:=range []string{"mcp.json","hooks","runtime","bin"}{if _,e:=os.Lstat(filepath.Join(root,optional));e==nil{groups=append(groups,optional)}else if !os.IsNotExist(e){return "",e}}
 for _,group:=range groups{
  start:=filepath.Join(root,group)
  e:=filepath.WalkDir(start,func(path string,d os.DirEntry,err error)error{
   if err!=nil{return err};if d.IsDir(){if d.Name()=="__pycache__"{return filepath.SkipDir};return nil}
   if d.Type()&os.ModeSymlink!=0||!d.Type().IsRegular(){return errors.New("nonregular package member")}
   if strings.HasSuffix(path,".pyc")||strings.HasSuffix(path,".pyo"){return nil}
   count++;if count>5000{return errors.New("package inventory exceeds limit")}
   limit:=int64(10<<20);if group=="bin"{limit=64<<20};b,e:=readBounded(path,limit);if e!=nil{return e};rel,_:=filepath.Rel(root,path);fmt.Fprintf(h,"%s\x00%s\n",filepath.ToSlash(rel),Digest(b));return nil
  });if e!=nil{return "",e}
 }
 return hex.EncodeToString(h.Sum(nil)),nil
}
