package software
import("strings";"testing")
func TestIndependentReleaseGate(t *testing.T){
 r:=ReleaseEvidence{Revision:strings.Repeat("a",40),Binaries:map[string]string{},Checks:map[string]ReleaseCheck{}}
 row,e:=AssessRelease(r);if e!=nil||row.Status!="blocked"||row.ReleaseAuthorized{t.Fatal(row,e)}
 for _,target:=range []string{"linux/amd64","linux/arm64","darwin/amd64","darwin/arm64","windows/amd64","windows/arm64"}{for _,bin:=range []string{"runtime-manager","software-manager"}{r.Binaries[target+"/"+bin]=strings.Repeat("b",64)}}
 for _,key:=range releaseChecks{r.Checks[key]=ReleaseCheck{"pass","synthetic fixture",strings.Repeat("c",64)}}
 row,e=AssessRelease(r);if e!=nil||row.Status!="recorded_candidate"||row.ReleaseAuthorized{t.Fatal(row,e)}
 delete(r.Checks,"security_review");row,e=AssessRelease(r);if e!=nil||row.Status!="blocked"{t.Fatal(row,e)}
}
