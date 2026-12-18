package manager
import("os";"path/filepath";"testing")
func TestHookOptInAndNoWrites(t *testing.T){
 state:=filepath.Join(t.TempDir(),"missing")
 for _,v:=range [][2]bool{{false,false},{true,false},{false,true}}{if len(Hook("openai",state,v[0],v[1]))!=0{t.Fatal("unrelated session not silent")}}
 if len(Hook("openai",state,true,true))!=1{t.Fatal("missing setup hint")}
 if len(Hook("copilot",state,true,true))!=1||len(Hook("copilot",state,true,false))!=0{t.Fatal("Copilot context mismatch")}
 if _,e:=os.Stat(state);!os.IsNotExist(e){t.Fatal("hook wrote state")}
}

func TestPackageHookSelection(t *testing.T){
 state:=filepath.Join(t.TempDir(),"missing")
 if len(HookForPackage("openai","",state,true,false))!=0||len(HookForPackage("unknown","",state,true,true))!=0{t.Fatal("unrelated hook emitted context")}
 if len(HookForPackage("copilot","",state,true,true))!=1{t.Fatal("selected diagnostic unavailable")}
 if _,e:=os.Stat(state);!os.IsNotExist(e){t.Fatal("hook wrote state")}
}
