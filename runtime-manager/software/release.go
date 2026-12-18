package software
import("errors";"regexp")
var revisionRE=regexp.MustCompile("^[a-f0-9]{40}$")
var releaseChecks=[]string{"native_tests","cross_compile","archive_install","winget_real_user_scope","brew_operator_review","apt_simulation","docker_local_lifecycle","native_apps","sdk_compile_and_link","usb_redaction","driver_review","inventory_isolation","security_review","dependency_license_review","binary_signing","sbom","rollback_rehearsal"}
type ReleaseCheck struct{Status,Reviewer,EvidenceSHA256 string}
type ReleaseEvidence struct{Revision string;Binaries map[string]string;Checks map[string]ReleaseCheck}
type ReleaseAssessment struct{Status string;Blockers []string;ReleaseAuthorized bool}
func AssessRelease(r ReleaseEvidence)(ReleaseAssessment,error){
 out:=ReleaseAssessment{Status:"blocked",Blockers:[]string{}}
 if !revisionRE.MatchString(r.Revision){return out,errors.New("exact source revision required")}
 for _,target:=range []string{"linux/amd64","linux/arm64","darwin/amd64","darwin/arm64","windows/amd64","windows/arm64"}{
  for _,bin:=range []string{"runtime-manager","software-manager"}{key:=target+"/"+bin;if !digestRE.MatchString(r.Binaries[key]){out.Blockers=append(out.Blockers,key+" digest missing")}}
 }
 if len(r.Binaries)!=12{out.Blockers=append(out.Blockers,"exact binary inventory required")}
 if len(r.Checks)!=len(releaseChecks){out.Blockers=append(out.Blockers,"exact evidence inventory required")}
 for _,key:=range releaseChecks{c:=r.Checks[key];if c.Status!="pass"||c.Reviewer==""||!digestRE.MatchString(c.EvidenceSHA256){out.Blockers=append(out.Blockers,key)}}
 if len(out.Blockers)==0{out.Status="recorded_candidate"}
 return out,nil
}
