package manager
import(
 "bufio"
 "context"
 "encoding/json"
 "errors"
 "fmt"
 "io"
 "os"
 "path/filepath"
)
func Confirm(in io.Reader,out io.Writer,id string)error{
 if !digestPattern.MatchString(id){return errors.New("invalid plan digest")}
 fmt.Fprintf(out,"Type APPROVE %s to execute this exact plan, or press Enter to decline:\n",id)
 scanner:=bufio.NewScanner(in);scanner.Buffer(make([]byte,256),1024)
 if !scanner.Scan()||scanner.Text()!="APPROVE "+id{return errors.New("approval declined")}
 return nil
}
type Deactivation struct{State,Package,PackageSHA256,ActiveSHA256,Environment string}
func(d Deactivation)ID()string{b,_:=json.Marshal(d);return Digest(b)}
func PlanDeactivate(pkg,state string)(Deactivation,error){
 var d Deactivation
 root,e:=canonicalDir(pkg);if e!=nil{return d,e}
 dest,e:=statePath(state);if e!=nil||within(root,dest)||within(dest,root){return d,errors.New("unsafe state root")}
 r,e:=readActive(dest);if e!=nil||r==nil{return d,errors.New("no valid active runtime")}
 h,e:=PackageDigest(root);if e!=nil||h!=r.PackageSHA256{return d,errors.New("active runtime not bound to current package")}
 b,e:=readBounded(filepath.Join(dest,"active.json"),64<<10);if e!=nil{return d,e}
 return Deactivation{dest,root,h,Digest(b),r.Environment},nil
}
func Deactivate(d Deactivation,approved string)error{
 if approved!=d.ID(){return errors.New("exact plan approval required")}
 release,e:=acquireState(d.State);if e!=nil{return e};defer release()
 now,e:=PlanDeactivate(d.Package,d.State);if e!=nil||now.ID()!=d.ID(){return errors.New("deactivation plan changed")}
 // Quarantine the active pointer only. Never recursively remove a venv, shared
 // download cache, another host's state, or user-owned resources.
 backup:=filepath.Join(d.State,"deactivated-"+d.ActiveSHA256+".json")
 if _,e=os.Lstat(backup);!os.IsNotExist(e){return errors.New("deactivation backup already exists")}
 return os.Rename(filepath.Join(d.State,"active.json"),backup)
}
func Repair(ctx context.Context,p Plan,approved,uvHash,lockHash string,runner Runner)(Receipt,error){
 lock,rows,e:=validateApproval(p,approved,uvHash,lockHash);if e!=nil{return Receipt{},e}
 if e=os.Mkdir(p.State,0700);e!=nil&&!os.IsExist(e){return Receipt{},e}
 current,e:=statePath(p.State);if e!=nil||current!=p.State{return Receipt{},errors.New("state path changed")}
 release,e:=acquireState(p.State);if e!=nil{return Receipt{},e};defer release()
 if _,e=readActive(p.State);e!=nil{return Receipt{},e}
 r,e:=installEnvironment(ctx,p,uvHash,lock,rows,runner);if e!=nil{return Receipt{},e}
 if e=publish(p.State,r);e!=nil{return Receipt{},e};return r,nil
}
func IsTerminal(f *os.File)bool{i,e:=f.Stat();return e==nil&&i.Mode()&os.ModeCharDevice!=0}
func SetupAction(command string)bool{return command=="setup"||command=="repair"||command=="upgrade"}
