package manager

import(
 "bytes"
 "encoding/json"
 "errors"
 "io"
 "regexp"
 "strings"
)
type UVAsset struct {
 Name string `json:"name"`
 SHA256 string `json:"sha256"`
 Bytes int64 `json:"bytes"`
}
type UVCatalog struct {
 Schema int `json:"schema"`
 Version string `json:"version"`
 Source string `json:"source"`
 Assets map[string]UVAsset `json:"assets"`
}
var uvVersion=regexp.MustCompile("^[0-9]+\\.[0-9]+\\.[0-9]+$")
var uvNames=map[string]string{
 "darwin/arm64":"uv-aarch64-apple-darwin.tar.gz",
 "darwin/amd64":"uv-x86_64-apple-darwin.tar.gz",
 "linux/arm64":"uv-aarch64-unknown-linux-gnu.tar.gz",
 "linux/amd64":"uv-x86_64-unknown-linux-gnu.tar.gz",
 "windows/arm64":"uv-aarch64-pc-windows-msvc.zip",
 "windows/amd64":"uv-x86_64-pc-windows-msvc.zip",
}
func DecodeUVCatalog(data []byte)(UVCatalog,error){
 var c UVCatalog
 if len(data)>64<<10{return c,errors.New("catalog exceeds limit")}
 d:=json.NewDecoder(bytes.NewReader(data));d.DisallowUnknownFields()
 if e:=d.Decode(&c);e!=nil{return c,e}
 var extra any;if d.Decode(&extra)!=io.EOF{return c,errors.New("trailing catalog data")}
 if c.Schema!=1||!uvVersion.MatchString(c.Version)||c.Source!="https://api.github.com/repos/astral-sh/uv/releases/tags/"+c.Version||len(c.Assets)!=len(uvNames){return c,errors.New("unsupported catalog")}
 for target,name:=range uvNames{
  a,ok:=c.Assets[target]
  if !ok||a.Name!=name||!digestPattern.MatchString(a.SHA256)||strings.Trim(a.SHA256,"0")==""||a.Bytes<=0||a.Bytes>64<<20{return c,errors.New("invalid platform artifact")}
 }
 return c,nil
}
type BootstrapPlan struct{Schema int;Catalog Input;Platform,Version,URL,State string;Asset UVAsset}
func(p BootstrapPlan)ID()string{b,_:=json.Marshal(p);return Digest(b)}
func PlanBootstrap(catalog,reviewed,state string)(BootstrapPlan,error){
 var p BootstrapPlan
 in,e:=fileInput(catalog,64<<10);if e!=nil||reviewed!=in.SHA256||!digestPattern.MatchString(reviewed){return p,errors.New("independently reviewed catalog digest required")}
 data,e:=verifyInput(in,64<<10);if e!=nil{return p,e}
 c,e:=DecodeUVCatalog(data);if e!=nil{return p,e}
 target:=platform();asset,ok:=c.Assets[target];if !ok{return p,errors.New("unsupported platform")}
 root,e:=statePath(state);if e!=nil||within(root,in.Path){return p,errors.New("separate dedicated state required")}
 return BootstrapPlan{1,in,target,c.Version,"https://github.com/astral-sh/uv/releases/download/"+c.Version+"/"+asset.Name,root,asset},nil
}
