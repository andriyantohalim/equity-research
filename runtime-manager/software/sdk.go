package software
import("context";"errors";"path/filepath";"runtime")
type ToolRequirement struct{Application,Member,Version string}
type SDKPlan struct{Schema int;Archive ArchivePlan;Receipt ArchiveReceipt;Tools []AppPlan}
func(p SDKPlan)Digest()string{return objectID(p)}
func PlanSDK(archive ArchivePlan,receipt ArchiveReceipt,tools []ToolRequirement)(SDKPlan,error){
 var p SDKPlan
 if len(tools)==0||len(tools)>16||archive.Platform!=runtime.GOOS+"/"+runtime.GOARCH{return p,errors.New("bounded native toolchain required")}
 if e:=VerifyArchive(archive,receipt);e!=nil{return p,e}
 seen:=map[string]bool{};members:=map[string]Member{};for _,m:=range archive.Members{members[m.Name]=m}
 for _,tool:=range tools{
  if seen[tool.Application]||!safeName(tool.Member){return p,errors.New("invalid or duplicate tool requirement")};seen[tool.Application]=true
  switch tool.Application{case "arm-gcc","riscv-gcc","cmake","ninja":default:return p,errors.New("unsupported SDK tool")}
  member,ok:=members[tool.Member];if !ok||(runtime.GOOS!="windows"&&!member.Executable){return p,errors.New("tool not in reviewed executable inventory")}
  path:=filepath.Join(archive.State,receipt.Directory,filepath.FromSlash(tool.Member))
  app,e:=PlanApp(AppRequest{tool.Application,path,member.SHA256,tool.Version});if e!=nil{return p,e};p.Tools=append(p.Tools,app)
 }
 p.Schema=1;p.Archive=archive;p.Receipt=receipt;return p,nil
}
func ProbeSDK(ctx context.Context,p SDKPlan,approved string,runner CommandRunner)([]AppObservation,error){
 if approved!=p.Digest()||p.Schema!=1||len(p.Tools)==0||len(p.Tools)>16{return nil,errors.New("approved SDK plan required")}
 if e:=VerifyArchive(p.Archive,p.Receipt);e!=nil{return nil,e}
 reqs:=[]ToolRequirement{}
 for _,app:=range p.Tools{
  root:=filepath.Join(p.Archive.State,p.Receipt.Directory)
  rel,e:=filepath.Rel(root,app.Request.Executable);if e!=nil||!inside(root,app.Request.Executable){return nil,errors.New("tool outside owned archive")}
  reqs=append(reqs,ToolRequirement{app.Request.Application,filepath.ToSlash(rel),app.Request.Version})
 }
 now,e:=PlanSDK(p.Archive,p.Receipt,reqs);if e!=nil||now.Digest()!=p.Digest(){return nil,errors.New("SDK plan changed")}
 rows:=[]AppObservation{}
 for _,app:=range p.Tools{row,e:=ProbeApp(ctx,app,app.Digest(),runner);if e!=nil{return nil,e};rows=append(rows,row)}
 if e:=VerifyArchive(p.Archive,p.Receipt);e!=nil{return nil,e};return rows,nil
}
