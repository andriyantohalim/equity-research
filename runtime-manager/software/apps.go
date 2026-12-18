package software
import(
 "context"
 "errors"
 "path/filepath"
 "regexp"
 "runtime"
 "strings"
)
type AppRequest struct{Application,Executable,ExecutableSHA256,Version string}
type AppPlan struct{Schema int;Request AppRequest;Platform string;Args []string}
type AppObservation struct{Schema int;Application,Version,ExecutableSHA256,PlanSHA256,Status string}
func(p AppPlan)Digest()string{return objectID(p)}
type appSpec struct{Names []string;Args []string;Pattern string}
var applications=map[string]appSpec{
 "arm-gcc":{[]string{"arm-none-eabi-gcc"},[]string{"-dumpfullversion"},"(?m)^([0-9]+\\.[0-9]+\\.[0-9]+)[\\r ]*$"},
 "riscv-gcc":{[]string{"riscv-none-elf-gcc","riscv32-unknown-elf-gcc","riscv64-unknown-elf-gcc"},[]string{"-dumpfullversion"},"(?m)^([0-9]+\\.[0-9]+\\.[0-9]+)[\\r ]*$"},
 "kicad":{[]string{"kicad-cli"},[]string{"version"},"(?m)^([0-9]+\\.[0-9]+\\.[0-9]+)[\\r ]*$"},
 "freecad":{[]string{"freecadcmd","freecad-cmd"},[]string{"--version"},"(?im)^FreeCAD(?:[ ]+version)?[ ]+([0-9]+\\.[0-9]+\\.[0-9]+)(?:[ \\r]|$)"},
 "cmake":{[]string{"cmake"},[]string{"--version"},"(?m)^cmake version ([0-9]+\\.[0-9]+\\.[0-9]+)[\\r ]*$"},
 "ninja":{[]string{"ninja"},[]string{"--version"},"(?m)^([0-9]+\\.[0-9]+\\.[0-9]+)[\\r ]*$"},
 "ngspice":{[]string{"ngspice"},[]string{"--version"},"(?im)^\\*+[ ]+ngspice-([0-9]+(?:\\.[0-9]+){0,2})(?:[ :\\r]|$)"},
}
var appVersion=regexp.MustCompile("^[0-9]+(?:\\.[0-9]+){0,2}$")
func PlanApp(r AppRequest)(AppPlan,error){
 var p AppPlan
 spec,ok:=applications[r.Application];if !ok||!appVersion.MatchString(r.Version)||!digestRE.MatchString(r.ExecutableSHA256){return p,errors.New("supported application, exact version and reviewed hash required")}
 path,e:=absFile(r.Executable);if e!=nil{return p,e};name:=strings.ToLower(filepath.Base(path));name=strings.TrimSuffix(name,".exe")
 matched:=false;for _,n:=range spec.Names{if n==name{matched=true}};if !matched{return p,errors.New("unsupported executable name")}
 h,e:=hashFile(path,MaxArchive);if e!=nil||h!=r.ExecutableSHA256{return p,errors.New("application executable checksum mismatch")}
 r.Executable=path
 return AppPlan{1,r,runtime.GOOS+"/"+runtime.GOARCH,append([]string(nil),spec.Args...)},nil
}
func ProbeApp(ctx context.Context,p AppPlan,approval string,runner CommandRunner)(AppObservation,error){
 var row AppObservation
 if approval!=p.Digest(){return row,errors.New("approved version probe required")}
 now,e:=PlanApp(p.Request);if e!=nil||now.Digest()!=p.Digest(){return row,errors.New("application plan changed")}
 // Never run an arbitrary CLI supplied by a manifest. Only fixed version flags.
 out,e:=runner.Run(ctx,p.Request.Executable,p.Args,commandEnv(nil));if e!=nil{return row,e}
 match:=regexp.MustCompile(applications[p.Request.Application].Pattern).FindStringSubmatch(out)
 if len(match)!=2||match[1]!=p.Request.Version{return row,errors.New("exact reported version not observed")}
 now,e=PlanApp(p.Request);if e!=nil||now.Digest()!=p.Digest(){return row,errors.New("application changed")}
 return AppObservation{1,p.Request.Application,match[1],p.Request.ExecutableSHA256,p.Digest(),"version_observed_candidate"},nil
}
