package manager
import("os";"path/filepath")
type Readiness struct {
 Status string `json:"status"`
 ExecutionLevel string `json:"execution_level"`
 AutomaticInstall bool `json:"automatic_install"`
 HostAcceptance string `json:"host_acceptance"`
 NextAction string `json:"next_action"`
 RestartRequired bool `json:"restart_required"`
}
func InspectReadiness(pkg,state string)Readiness{
 r:=Readiness{Status:"setup_required",ExecutionLevel:"withheld",HostAcceptance:"not_established",NextAction:"Use the guided setup skill; review and approve provisioning in the local terminal."}
 root,e:=canonicalDir(pkg);if e!=nil{return r}
 dest,e:=statePath(state);if e!=nil||within(root,dest)||within(dest,root){return r}
 if _,e=os.Lstat(filepath.Join(dest,"install.lock"));!os.IsNotExist(e){r.Status="transaction_pending";r.NextAction="Inspect the current installation transaction; do not start another.";return r}
 receipt,e:=readActive(dest);if e!=nil{r.Status="repair_required";r.NextAction="Inspect corrupt or unreadable state; do not remove data automatically.";return r}
 if receipt==nil{return r}
 hash,e:=PackageDigest(root);if e!=nil||hash!=receipt.PackageSHA256{r.Status="requalification_required";r.NextAction="Review current package and requalify the approved runtime.";return r}
 for _,required:=range []string{"locked_packages","analytics","exports","mcp"}{
  found:=false;for _,c:=range receipt.Checks{if c==required{found=true;break}}
  if !found{r.Status="requalification_required";r.NextAction="Local MCP profile requires complete qualification.";return r}
 }
 // No interpreter execution in the diagnostic status tool. The receipt is advisory
 // and the next connection still has to run BackendCandidate checks.
 r.Status="restart_required";r.RestartRequired=true;r.NextAction="An active receipt matches the package. Reconnect MCP to execute fresh backend qualification; this is not proof of runtime readiness."
 return r
}
