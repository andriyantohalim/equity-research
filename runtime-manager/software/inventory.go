package software
import("errors";"sort")
type ArchiveEntry struct{Plugin,Instance string;Plan ArchivePlan;Receipt ArchiveReceipt}
type ApplicationEntry struct{Plugin,Instance string;Request AppRequest}
type InventoryRequest struct{Archives []ArchiveEntry;Applications []ApplicationEntry}
type InventoryRow struct{Plugin,Instance,Kind,ID,Version,Identity,Status string}
type Inventory struct{Schema int;Rows []InventoryRow;SharedWritableState bool;HostAcceptance string}
func InventoryOf(r InventoryRequest)(Inventory,error){
 result:=Inventory{Schema:1,Rows:[]InventoryRow{},HostAcceptance:"not_established"}
 if len(r.Archives)+len(r.Applications)>256{return result,errors.New("inventory exceeds bound")}
 seen:=map[string]bool{};owners:=map[string]string{}
 add:=func(row InventoryRow)error{
  if !token.MatchString(row.Plugin)||!token.MatchString(row.Instance)||!token.MatchString(row.ID)||!token.MatchString(row.Version)||!digestRE.MatchString(row.Identity){return errors.New("invalid inventory identity")}
  k:=row.Plugin+"/"+row.Instance+"/"+row.Kind+"/"+row.ID
  if seen[k]{return errors.New("duplicate inventory entry")};seen[k]=true;result.Rows=append(result.Rows,row);return nil
 }
 for _,entry:=range r.Archives{
  root,e:=rootPath(entry.Plan.State);if e!=nil{return result,e};owner:=entry.Plugin+"/"+entry.Instance
  for other,old:=range owners{if old!=owner&&(inside(other,root)||inside(root,other)){return result,errors.New("overlapping cross-instance state")}}
  owners[root]=owner
  status:="content_verified_candidate";if VerifyArchive(entry.Plan,entry.Receipt)!=nil{status="blocked"}
  if e:=add(InventoryRow{entry.Plugin,entry.Instance,"archive",entry.Plan.ID,entry.Plan.Version,entry.Plan.Digest(),status});e!=nil{return result,e}
 }
 for _,entry:=range r.Applications{
  status:="present_unqualified";plan,e:=PlanApp(entry.Request);if e!=nil{status="blocked"}
  identity:=objectID(entry.Request);if e==nil{identity=plan.Digest()}
  if e:=add(InventoryRow{entry.Plugin,entry.Instance,"application",entry.Request.Application,entry.Request.Version,identity,status});e!=nil{return result,e}
 }
 sort.Slice(result.Rows,func(i,j int)bool{a,b:=result.Rows[i],result.Rows[j];return a.Plugin+"/"+a.Instance+"/"+a.Kind+"/"+a.ID<b.Plugin+"/"+b.Instance+"/"+b.Kind+"/"+b.ID})
 return result,nil
}
