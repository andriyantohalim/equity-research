package manager
import("context";"testing")
func TestGuidedApprovalBeforeAnyWork(t *testing.T){
 calls:=0;download:=func(context.Context,string,int64)([]byte,error){calls++;return nil,nil}
 runner:=runnerFunc(func(context.Context,string,[]string,[]string,string)(string,error){calls++;return "",nil})
 p:=GuidedPlan{Schema:1}
 if _,e:=ApplyGuided(context.Background(),p,"bad",download,runner);e==nil||calls!=0{t.Fatal("unapproved work")}
 if _,e:=ApplyGuided(context.Background(),p,p.ID(),download,runner);e==nil||calls!=0{t.Fatal("invalid plan executed")}
}
