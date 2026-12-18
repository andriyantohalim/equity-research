package manager
import (
 "context"
 "errors"
 "fmt"
 "io"
 "os"
 "os/exec"
 "path/filepath"
 "runtime"
 "strings"
 "time"
)
type Runner interface { Run(context.Context,string,[]string,[]string,string)(string,error) }
type NativeRunner struct{}
type limitedOutput struct{ data []byte }
func (w *limitedOutput)Write(p []byte)(int,error){n:=len(p);remain:=(1<<20)-len(w.data);if remain>0{if len(p)>remain{p=p[:remain]};w.data=append(w.data,p...)};return n,nil}
func (NativeRunner)Run(ctx context.Context,bin string,args,env []string,dir string)(string,error){
 if !filepath.IsAbs(bin){return "",errors.New("absolute executable required")}
 ctx,cancel:=context.WithTimeout(ctx,20*time.Minute);defer cancel()
 cmd:=exec.CommandContext(ctx,bin,args...);cmd.Dir=dir;cmd.Env=env
 var out,stderr limitedOutput;cmd.Stdout=&out;cmd.Stderr=&stderr
 if e:=cmd.Run();e!=nil{return "",fmt.Errorf("approved subprocess failed: %s",filepath.Base(bin))}
 return strings.TrimSpace(string(out.data)),nil
}
func safeChild(root,name string)(string,error){
 if filepath.Base(name)!=name||name=="."||name==".."{return "",errors.New("invalid state member")}
 p:=filepath.Join(root,name);if e:=os.Mkdir(p,0700);e!=nil&&!os.IsExist(e){return "",e}
 i,e:=os.Lstat(p);if e!=nil||!i.IsDir()||i.Mode()&os.ModeSymlink!=0{return "",errors.New("unsafe state member")}
 actual,e:=filepath.EvalSymlinks(p);if e!=nil||!within(root,actual){return "",errors.New("state member escaped")}
 return p,nil
}
func cleanEnv(state,pythonDir,cache string)[]string{
 // Avoid inherited pip, uv, Python, index and executable configuration.
 env:=[]string{}
 for _,k:=range []string{"SYSTEMROOT","WINDIR","COMSPEC","TEMP","TMP","TMPDIR","LANG","LC_ALL"}{if v,ok:=os.LookupEnv(k);ok{env=append(env,k+"="+v)}}
 env=append(env,"HOME="+state,"USERPROFILE="+state,"UV_PYTHON_INSTALL_DIR="+pythonDir,"UV_CACHE_DIR="+cache,"PYTHONNOUSERSITE=1","MPLBACKEND=Agg")
 return env
}
func verifyInput(in Input,max int64)([]byte,error){
 if !digestPattern.MatchString(in.SHA256)||!filepath.IsAbs(in.Path){return nil,errors.New("reviewed input required")}
 b,e:=readBounded(in.Path,max);if e!=nil||Digest(b)!=in.SHA256{return nil,errors.New("approved input changed")}
 return b,nil
}
func stageUV(p Plan, trusted string)(string,error){
 if trusted!=p.UV.SHA256||!digestPattern.MatchString(trusted){return "",errors.New("independently reviewed uv digest required")}
 b,e:=verifyInput(p.UV,128<<20);if e!=nil{return "",e}
 binDir,e:=safeChild(p.State,"bin");if e!=nil{return "",e}
 name:="uv-"+trusted;if runtime.GOOS=="windows"{name+=".exe"}
 target:=filepath.Join(binDir,name)
 if i,e:=os.Lstat(target);e==nil{
  if !i.Mode().IsRegular()||i.Mode()&os.ModeSymlink!=0{return "",errors.New("unsafe staged uv")}
  if _,e=verifyInput(Input{target,trusted},128<<20);e!=nil{return "",e};return target,nil
 }else if !os.IsNotExist(e){return "",e}
 f,e:=os.OpenFile(target,os.O_WRONLY|os.O_CREATE|os.O_EXCL,0700);if e!=nil{return "",e}
 if _,e=f.Write(b);e!=nil{f.Close();return "",e};if e=f.Sync();e!=nil{f.Close();return "",e};if e=f.Close();e!=nil{return "",e}
 return target,nil
}
func preparePython(ctx context.Context,p Plan,trusted string,runner Runner)(string,string,[]string,error){
 uv,e:=stageUV(p,trusted);if e!=nil{return "","",nil,e}
 pyDir,e:=safeChild(p.State,"python");if e!=nil{return "","",nil,e}
 cache,e:=safeChild(p.State,"cache");if e!=nil{return "","",nil,e}
 env:=cleanEnv(p.State,pyDir,cache)
 run:=func(args ...string)(string,error){return runner.Run(ctx,uv,append([]string{"--no-config","--cache-dir",cache},args...),env,p.State)}
 if _,e=run("python","install","--no-bin","--install-dir",pyDir,p.Python);e!=nil{return "","",nil,e}
 raw,e:=run("python","find","--managed-python","--no-python-downloads",p.Python);if e!=nil{return "","",nil,e}
 if !filepath.IsAbs(raw)||strings.ContainsAny(raw,"\r\n"){return "","",nil,errors.New("invalid managed interpreter path")}
 py,e:=filepath.EvalSymlinks(raw);if e!=nil||!within(pyDir,py){return "","",nil,errors.New("interpreter outside managed storage")}
 v,e:=runner.Run(ctx,py,[]string{"-I","-c","import sys; print('.'.join(map(str,sys.version_info[:3])))"},env,p.State)
 if e!=nil||v!=p.Python{return "","",nil,errors.New("managed interpreter version mismatch")}
 return uv,py,env,nil
}
var _ io.Writer=(*limitedOutput)(nil)
