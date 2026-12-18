package main
import (
 "context"
 "encoding/json"
 "flag"
 "fmt"
 "io"
 "os"
 "runtime"
 "equityresearch/runtime-manager/internal/manager"
)
func run(args []string,out,errout io.Writer)int{
 if len(args)==1&&args[0]=="status"{return emit(out,manager.InspectReadiness(os.Getenv("PLUGIN_ROOT"),os.Getenv("PLUGIN_DATA")))}
 if len(args)==1&&args[0]=="serve"{if e:=manager.Serve(context.Background(),os.Getenv("PLUGIN_ROOT"),os.Getenv("PLUGIN_DATA"),os.Stdin,out,errout);e!=nil{return 2};return 0}
 if len(args)==2&&args[0]=="hook"{return emit(out,manager.HookForPackage(args[1],os.Getenv("PLUGIN_ROOT"),os.Getenv("PLUGIN_DATA"),os.Getenv("EQUITY_RESEARCH_HOOK_HINTS")=="1",os.Getenv("EQUITY_RESEARCH_SELECTED")=="1"))}
 if len(args)==1&&args[0]=="version"{fmt.Fprintln(out,"runtime-manager development candidate 0.1.0",runtime.GOOS+"/"+runtime.GOARCH);return 0}
 if len(args)>0&&(args[0]=="guided-plan"||args[0]=="guided-setup"){
  flags:=flag.NewFlagSet(args[0],flag.ContinueOnError);flags.SetOutput(errout)
  pkg:=flags.String("package",os.Getenv("PLUGIN_ROOT"),"installed plugin")
  state:=flags.String("state",os.Getenv("PLUGIN_DATA"),"dedicated state")
  manifest:=flags.String("manifest","","runtime manifest")
  profile:=flags.String("profile","local-mcp","runtime profile")
  python:=flags.String("python","","exact Python patch version")
  catalog:=flags.String("catalog","","reviewed uv catalog")
  catalogHash:=flags.String("trusted-catalog-sha256","","reviewed catalog digest")
  lock:=flags.String("lock","","reviewed dependency lock")
  lockHash:=flags.String("trusted-lock-sha256","","reviewed lock digest")
  if flags.Parse(args[1:])!=nil||flags.NArg()!=0{return 2}
  p,e:=manager.PlanGuided(*manifest,*profile,*pkg,*state,*python,*catalog,*catalogHash,*lock,*lockHash);if e!=nil{fmt.Fprintln(errout,e);return 2}
  approval:=manager.Digest([]byte("guided-setup:"+p.ID()))
  if emit(out,map[string]any{"plan":p,"plan_sha256":p.ID(),"approval_sha256":approval,"installation_performed":false})!=0{return 2}
  if args[0]=="guided-plan"{return 0}
  if !manager.IsTerminal(os.Stdin)||manager.Confirm(os.Stdin,errout,approval)!=nil{return 2}
  r,e:=manager.ApplyGuided(context.Background(),p,p.ID(),manager.OfficialDownload,manager.NativeRunner{});if e!=nil{fmt.Fprintln(errout,e);return 2};return emit(out,r)
 }
 if len(args)>0&&(args[0]=="bootstrap-plan"||args[0]=="bootstrap"){
  flags:=flag.NewFlagSet(args[0],flag.ContinueOnError);flags.SetOutput(errout)
  catalog:=flags.String("catalog","","reviewed uv catalog")
  hash:=flags.String("trusted-catalog-sha256","","independently reviewed catalog digest")
  state:=flags.String("state",os.Getenv("PLUGIN_DATA"),"dedicated state")
  if flags.Parse(args[1:])!=nil||flags.NArg()!=0{return 2}
  p,e:=manager.PlanBootstrap(*catalog,*hash,*state);if e!=nil{fmt.Fprintln(errout,e);return 2}
  approval:=manager.Digest([]byte("bootstrap:"+p.ID()))
  if emit(out,map[string]any{"plan":p,"plan_sha256":p.ID(),"approval_sha256":approval,"download_performed":false})!=0{return 2}
  if args[0]=="bootstrap-plan"{return 0}
  if !manager.IsTerminal(os.Stdin)||manager.Confirm(os.Stdin,errout,approval)!=nil{return 2}
  r,e:=manager.AcquireBootstrap(context.Background(),p,p.ID(),manager.OfficialDownload);if e!=nil{fmt.Fprintln(errout,e);return 2};return emit(out,r)
 }
 if len(args)>0&&(args[0]=="plan-deactivate"||args[0]=="deactivate"){
  flags:=flag.NewFlagSet(args[0],flag.ContinueOnError);flags.SetOutput(errout)
  pkg:=flags.String("package",os.Getenv("PLUGIN_ROOT"),"installed plugin");state:=flags.String("state",os.Getenv("PLUGIN_DATA"),"plugin state")
  if flags.Parse(args[1:])!=nil||flags.NArg()!=0{return 2}
  d,e:=manager.PlanDeactivate(*pkg,*state);if e!=nil{fmt.Fprintln(errout,e);return 2}
  if emit(out,map[string]any{"plan":d,"plan_sha256":d.ID(),"action":"deactivate_only","preserve":"all environments and caches"})!=0{return 2}
  if args[0]=="plan-deactivate"{return 0}
  if !manager.IsTerminal(os.Stdin)||manager.Confirm(os.Stdin,errout,d.ID())!=nil{return 2}
  if e=manager.Deactivate(d,d.ID());e!=nil{fmt.Fprintln(errout,e);return 2}
  return emit(out,map[string]any{"status":"deactivated","deleted_environments":0})
 }
 if len(args)==0||(args[0]!="plan"&&args[0]!="apply"&&!manager.SetupAction(args[0])){fmt.Fprintln(errout,"usage: runtime-manager version | plan/apply [flags]");return 2}
 flags:=flag.NewFlagSet(args[0],flag.ContinueOnError);flags.SetOutput(errout)
 manifest:=flags.String("manifest","","absolute reviewed manifest")
 profile:=flags.String("profile","local-mcp","runtime profile")
 pkg:=flags.String("package",os.Getenv("PLUGIN_ROOT"),"absolute installed package")
 state:=flags.String("state",os.Getenv("PLUGIN_DATA"),"dedicated external state directory")
 python:=flags.String("python","","exact supported Python patch version")
 uv:=flags.String("uv","","absolute reviewed uv executable")
 lock:=flags.String("lock","","absolute reviewed platform lock")
 approved:=flags.String("approve-plan","","exact digest from a separately reviewed plan")
 uvHash:=flags.String("trusted-uv-sha256","","independently reviewed uv digest")
 lockHash:=flags.String("trusted-lock-sha256","","independently reviewed platform lock digest")
 if flags.Parse(args[1:])!=nil||flags.NArg()!=0{return 2}
 p,e:=manager.NewPlan(*manifest,*profile,*pkg,*state,*python,*uv,*lock);if e!=nil{fmt.Fprintln(errout,"plan blocked:",e);return 2}
 if manager.SetupAction(args[0]){
  actionID:=manager.Digest([]byte(args[0]+":"+p.ID()))
  if emit(out,map[string]any{"plan":p,"plan_sha256":p.ID(),"action":args[0],"approval_sha256":actionID,"host_acceptance":"not_established"})!=0{return 2}
  if !manager.IsTerminal(os.Stdin)||manager.Confirm(os.Stdin,errout,actionID)!=nil{return 2}
  action:=manager.Apply;if args[0]=="repair"{action=manager.Repair}
  r,e:=action(context.Background(),p,p.ID(),*uvHash,*lockHash,manager.NativeRunner{});if e!=nil{fmt.Fprintln(errout,"setup blocked:",e);return 2};return emit(out,r)
 }
 if args[0]=="apply"{r,e:=manager.Apply(context.Background(),p,*approved,*uvHash,*lockHash,manager.NativeRunner{});if e!=nil{fmt.Fprintln(errout,"provisioning blocked:",e);return 2};return emit(out,r)}
 return emit(out,map[string]any{"status":"plan_candidate","plan":p,"plan_sha256":p.ID(),"installation_performed":false,"host_acceptance":"not_established"})
}
func emit(out io.Writer,value any)int{enc:=json.NewEncoder(out);enc.SetIndent("","  ");if e:=enc.Encode(value);e!=nil{return 2};return 0}
func main(){os.Exit(run(os.Args[1:],os.Stdout,os.Stderr))}
