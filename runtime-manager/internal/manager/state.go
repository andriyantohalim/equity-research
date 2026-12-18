package manager
import(
 "bytes"
 "context"
 "encoding/json"
 "errors"
 "io"
 "os"
 "path/filepath"
 "regexp"
)
var candidateName=regexp.MustCompile("^candidate-[0-9]+$")
func acquireState(root string)(func(),error){
 path:=filepath.Join(root,"install.lock")
 if e:=os.Mkdir(path,0700);e!=nil{return nil,errors.New("installation lock exists or cannot be acquired; inspect before recovery")}
 return func(){_ = os.Remove(path)},nil
}
func readActive(root string)(*Receipt,error){
 path:=filepath.Join(root,"active.json");i,e:=os.Lstat(path)
 if os.IsNotExist(e){return nil,nil}
 if e!=nil||!i.Mode().IsRegular()||i.Mode()&os.ModeSymlink!=0{return nil,errors.New("unsafe active state")}
 b,e:=readBounded(path,64<<10);if e!=nil{return nil,e}
 var row Receipt;d:=json.NewDecoder(bytes.NewReader(b));d.DisallowUnknownFields()
 if d.Decode(&row)!=nil{return nil,errors.New("corrupt active state")}
 var extra any;if d.Decode(&extra)!=io.EOF{return nil,errors.New("trailing active state")}
 if row.Schema!=1||row.Status!="qualified"||row.HostAcceptance!="not_established"||!candidateName.MatchString(row.Environment)||!digestPattern.MatchString(row.DependencySHA256)||!digestPattern.MatchString(row.PackageSHA256)||!digestPattern.MatchString(row.PlanSHA256)||!pythonVersion.MatchString(row.Python){
  return nil,errors.New("invalid advisory active state")
 }
 return &row,nil
}
func publish(root string,row Receipt)error{
 path:=filepath.Join(root,"active.json")
 if _,e:=readActive(root);e!=nil{return e}
 f,e:=os.CreateTemp(root,".active-");if e!=nil{return e}
 name:=f.Name();defer os.Remove(name)
 enc:=json.NewEncoder(f);enc.SetIndent("","  ")
 if e=enc.Encode(row);e!=nil{f.Close();return e}
 if e=f.Sync();e!=nil{f.Close();return e};if e=f.Close();e!=nil{return e}
 // The environment is never moved: virtual environments contain absolute paths.
 // Publish the pointer only after successful qualification.
 return os.Rename(name,path)
}
func requalify(ctx context.Context,p Plan,old Receipt,uvHash string,rows map[string]string,runner Runner)(Receipt,error){
 if old.Python!=p.Python||!candidateName.MatchString(old.Environment){return Receipt{},errors.New("invalid previous environment")}
 envRoot,e:=safeChild(p.State,"environments");if e!=nil{return Receipt{},e}
 folder:=filepath.Join(envRoot,old.Environment)
 for _,path:=range []string{folder,filepath.Join(folder,"venv")}{
  i,e:=os.Lstat(path);if e!=nil||!i.IsDir()||i.Mode()&os.ModeSymlink!=0{return Receipt{},errors.New("previous environment missing or unsafe")}
 }
 uv,e:=stageUV(p,uvHash);if e!=nil{return Receipt{},e}
 pyDir,e:=safeChild(p.State,"python");if e!=nil{return Receipt{},e}
 cache,e:=safeChild(p.State,"cache");if e!=nil{return Receipt{},e}
 env:=cleanEnv(p.State,pyDir,cache);python:=venvPython(filepath.Join(folder,"venv"))
 actual,e:=filepath.EvalSymlinks(python);if e!=nil||(!within(folder,actual)&&!within(pyDir,actual)){return Receipt{},errors.New("previous interpreter escaped managed storage")}
 version,e:=runner.Run(ctx,python,[]string{"-I","-c","import sys; print('.'.join(map(str,sys.version_info[:3])))"},env,p.State);if e!=nil||version!=p.Python{return Receipt{},errors.New("previous interpreter version changed")}
 if _,e=runner.Run(ctx,uv,[]string{"--no-config","--cache-dir",cache,"pip","check","--python",python},env,p.State);e!=nil{return Receipt{},e}
 checks,e:=qualifyEnvironment(ctx,p,python,rows,env,runner);if e!=nil{return Receipt{},e}
 return Receipt{1,"qualified",p.ID(),p.PackageSHA256,old.Environment,p.Python,dependencyID(p),checks,"not_established"},nil
}
