package software
import("strings";"testing")
func TestWinGetPlan(t *testing.T){
 r:=NativeRequest{"winget","Kitware.CMake","4.0.1","winget.exe",strings.Repeat("a",64)}
 p,e:=nativeArgs(r,"windows");if e!=nil{t.Fatal(e)}
 cmd:=strings.Join(p.InstallArgs," ");if !strings.Contains(cmd,"--exact --version 4.0.1 --scope user --source winget")||strings.Contains(cmd,"--accept")||strings.Contains(cmd,"--force"){t.Fatal(cmd)}
 if _,e=nativeArgs(r,"linux");e==nil{t.Fatal("wrong platform")}
 r.Package="--force";if _,e=nativeArgs(r,"windows");e==nil{t.Fatal("option injection")}
}

func TestHomebrewManualPlan(t *testing.T){
 r:=NativeRequest{"brew","python@3.12","3.12.12","brew",strings.Repeat("b",64)}
 p,e:=nativeArgs(r,"darwin");if e!=nil||p.Mode!="manual_only"||strings.Join(p.InstallArgs," ")!="install --formula python@3.12"{t.Fatal(p,e)}
 if !strings.Contains(strings.Join(p.Environment," "),"HOMEBREW_NO_INSTALL_UPGRADE=1"){t.Fatal(p)}
 r.Package="evil/tap/formula";if _,e=nativeArgs(r,"darwin");e==nil{t.Fatal("arbitrary tap")}
}

func TestAPTManualPlan(t *testing.T){
 r:=NativeRequest{"apt","gcc-arm-none-eabi","15:14.2.rel1-1","apt-get",strings.Repeat("a",64)}
 p,e:=nativeArgs(r,"linux");if e!=nil||p.Scope!="system"||p.Mode!="manual_only"{t.Fatal(p,e)}
 if strings.Join(p.InspectArgs," ")!="--simulate --no-install-recommends install gcc-arm-none-eabi=15:14.2.rel1-1"{t.Fatal(p.InspectArgs)}
 r.Package="--allow-unauthenticated";if _,e=nativeArgs(r,"linux");e==nil{t.Fatal("option injection")}
}
