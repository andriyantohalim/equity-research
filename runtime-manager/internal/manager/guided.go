package manager
import("context";"encoding/json";"errors")
type GuidedPlan struct{Schema int; Bootstrap BootstrapPlan; Research Plan; TrustedLockSHA256 string}
func(p GuidedPlan)ID()string{b,_:=json.Marshal(p);return Digest(b)}
func PlanGuided(manifest,profile,pkg,state,python,catalog,catalogHash,lock,lockHash string)(GuidedPlan,error){
 var plan GuidedPlan
 if profile!="research"&&profile!="local-mcp"{return plan,errors.New("guided setup requires a local runtime profile")}
 p,e:=NewPlan(manifest,profile,pkg,state,python,"",lock);if e!=nil{return plan,e}
 if _,_,e=verifyLock(p,lockHash);e!=nil{return plan,e}
 b,e:=PlanBootstrap(catalog,catalogHash,state);if e!=nil||b.State!=p.State{return plan,errors.New("reviewed bootstrap and lock required")}
 return GuidedPlan{1,b,p,lockHash},nil
}
func ApplyGuided(ctx context.Context,p GuidedPlan,approved string,download Download,runner Runner)(Receipt,error){
 if approved!=p.ID()||p.Schema!=1{return Receipt{},errors.New("exact combined plan approval required")}
 old:=p.Research
 current,e:=PlanGuided(old.Manifest.Path,old.Profile,old.Package,old.State,old.Python,p.Bootstrap.Catalog.Path,p.Bootstrap.Catalog.SHA256,old.Lock.Path,p.TrustedLockSHA256)
 if e!=nil||current.ID()!=p.ID(){return Receipt{},errors.New("combined plan changed")}
 boot,e:=AcquireBootstrap(ctx,p.Bootstrap,p.Bootstrap.ID(),download);if e!=nil{return Receipt{},e}
 ready,e:=NewPlan(old.Manifest.Path,old.Profile,old.Package,old.State,old.Python,boot.UV.Path,old.Lock.Path)
 if e!=nil{return Receipt{},e}
 compare:=ready;compare.UV=Input{}
 if compare.ID()!=old.ID()||ready.UV!=boot.UV{return Receipt{},errors.New("research plan or extracted artifact changed")}
 // Derived UV digest is bound to the independently approved archive. Apply rechecks
 // the manifest, package, lock and UV before starting any process.
 return Apply(ctx,ready,ready.ID(),boot.UV.SHA256,p.TrustedLockSHA256,runner)
}
