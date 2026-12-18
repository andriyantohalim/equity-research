package software
import(
 "context"
 "errors"
 "io"
 "os"
 "os/exec"
 "path/filepath"
 "regexp"
 "runtime"
 "strings"
 "time"
)
type NativeRequest struct{Provider,Package,Version,Executable,ExecutableSHA256 string}
type NativePlan struct{Schema int;Request NativeRequest;Platform,Scope,Mode string;InspectArgs,InstallArgs,Environment,Warnings []string}
func(p NativePlan)Digest()string{return objectID(p)}
var brewFormula=regexp.MustCompile("^[a-z0-9][a-z0-9+_.-]{0,63}(@[0-9]+(\\.[0-9]+)?)?$")
var aptPackage=regexp.MustCompile("^[a-z0-9][a-z0-9+.-]{0,79}$")
var aptVersion=regexp.MustCompile("^[0-9][a-zA-Z0-9.+:~_-]{0,79}$")
var wingetID=regexp.MustCompile("^[A-Za-z0-9][A-Za-z0-9.-]{1,127}$")
func nativeArgs(r NativeRequest,osName string)(NativePlan,error){
 p:=NativePlan{Schema:1,Request:r,Platform:osName,Mode:"operator_execution"}
 if (r.Provider!="apt"&&!token.MatchString(r.Version))||!digestRE.MatchString(r.ExecutableSHA256){return p,errors.New("explicit version and reviewed executable hash required")}
 switch r.Provider{
 case "winget":
  if osName!="windows"||!wingetID.MatchString(r.Package)||!strings.EqualFold(filepath.Base(r.Executable),"winget.exe"){return p,errors.New("Windows WinGet exact package required")}
  p.Scope="user";p.InspectArgs=[]string{"show","--id",r.Package,"--exact","--version",r.Version,"--source","winget"}
  p.InstallArgs=[]string{"install","--id",r.Package,"--exact","--version",r.Version,"--scope","user","--source","winget","--interactive","--no-upgrade"}
  p.Warnings=[]string{"WinGet source and installer trust are separate from executable SHA-256; dependencies and installer side effects are not independently locked.","Installer or source license agreements require the operator; no automatic agreement, elevation, force or hash bypass."}
 case "brew":
  if (osName!="darwin"&&osName!="linux")||!brewFormula.MatchString(r.Package)||filepath.Base(r.Executable)!="brew"{return p,errors.New("reviewed core Homebrew formula required")}
  p.Scope="homebrew_prefix";p.Mode="manual_only"
  p.InspectArgs=[]string{"info","--json=v2","--formula",r.Package}
  p.InstallArgs=[]string{"install","--formula",r.Package}
  p.Environment=[]string{"HOMEBREW_NO_AUTO_UPDATE=1","HOMEBREW_NO_INSTALL_UPGRADE=1","HOMEBREW_NO_ANALYTICS=1"}
  p.Warnings=[]string{"Formula names do not pin exact patch releases or transitive dependencies. Review current formula metadata and installed version before human execution.","No automatic taps, casks, sudo, upgrades or uninstalls. The version field is a required target, not a guaranteed resolution."}
 case "apt":
  if osName!="linux"||!aptPackage.MatchString(r.Package)||!aptVersion.MatchString(r.Version)||filepath.Base(r.Executable)!="apt-get"{return p,errors.New("Debian/Ubuntu exact package and version required")}
  p.Scope="system";p.Mode="manual_only"
  spec:=r.Package+"="+r.Version
  p.InspectArgs=[]string{"--simulate","--no-install-recommends","install",spec}
  p.InstallArgs=[]string{"--no-install-recommends","install",spec}
  p.Warnings=[]string{"Requires Debian-family repositories and operator-administered package policy. Inspect simulated changes, dependencies and removals before installation.","No sudo, automatic yes, source changes, unsigned packages or automatic system modification. APT resolution is not a complete hash lock."}
 default:return p,errors.New("unsupported provider")
 }
 return p,nil
}
func PlanNative(r NativeRequest)(NativePlan,error){
 var p NativePlan
 path,e:=absFile(r.Executable);if e!=nil{return p,e}
 h,e:=hashFile(path,MaxArchive);if e!=nil||h!=r.ExecutableSHA256{return p,errors.New("package manager executable checksum mismatch")}
 r.Executable=path
 return nativeArgs(r,runtime.GOOS)
}
type CommandRunner interface{Run(context.Context,string,[]string,[]string)(string,error)}
type BoundedRunner struct{}
type capped struct{b []byte;overflow bool}
func(w *capped)Write(p []byte)(int,error){n:=len(p);left:=(1<<20)-len(w.b);if left<=0&&n>0{w.overflow=true};if left>0{if len(p)>left{w.overflow=true;p=p[:left]};w.b=append(w.b,p...)};return n,nil}
func(BoundedRunner)Run(ctx context.Context,bin string,args,env []string)(string,error){
 if !filepath.IsAbs(bin){return "",errors.New("absolute executable required")}
 ctx,cancel:=context.WithTimeout(ctx,90*time.Second);defer cancel()
 cmd:=exec.CommandContext(ctx,bin,args...);cmd.Env=env;var stdout,stderr capped;cmd.Stdout=&stdout;cmd.Stderr=&stderr
 if e:=cmd.Run();e!=nil{return "",errors.New("reviewed command failed")};if stdout.overflow||stderr.overflow{return "",errors.New("command output exceeds limit")};return string(stdout.b),nil
}
func commandEnv(extra []string)[]string{
 env:=[]string{};for _,k:=range []string{"HOME","USERPROFILE","LOCALAPPDATA","APPDATA","SYSTEMROOT","WINDIR","TEMP","TMP","TMPDIR","LANG","LC_ALL","PATH"}{if v,ok:=os.LookupEnv(k);ok{env=append(env,k+"="+v)}}
 return append(env,extra...)
}
func InspectNative(ctx context.Context,p NativePlan,runner CommandRunner)(string,error){
 current,e:=PlanNative(p.Request);if e!=nil||current.Digest()!=p.Digest(){return "",errors.New("native plan changed")}
 return runner.Run(ctx,p.Request.Executable,p.InspectArgs,commandEnv(p.Environment))
}
// ApplyWinGet is deliberately only an interactive, explicit operator entrypoint.
// An exit code is not package qualification; separately verify the installed app.
func ApplyWinGet(ctx context.Context,p NativePlan,approval string,in *os.File,out,errout io.Writer)error{
 if approval!=p.Digest()||p.Request.Provider!="winget"||p.Mode!="operator_execution"{return errors.New("approved WinGet plan required")}
 i,e:=in.Stat();if e!=nil||i.Mode()&os.ModeCharDevice==0{return errors.New("interactive operator terminal required")}
 current,e:=PlanNative(p.Request);if e!=nil||current.Digest()!=p.Digest(){return errors.New("native plan changed")}
 ctx,cancel:=context.WithTimeout(ctx,30*time.Minute);defer cancel()
 cmd:=exec.CommandContext(ctx,p.Request.Executable,p.InstallArgs...);cmd.Env=commandEnv(p.Environment);cmd.Stdin=in;cmd.Stdout=out;cmd.Stderr=errout
 return cmd.Run()
}
