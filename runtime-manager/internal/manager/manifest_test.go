package manager
import "testing"
func TestManifest(t *testing.T){
 good:=[]byte("{\"schema\":1,\"plugin\":\"equity-research\",\"profiles\":{\"research\":{\"provider\":\"uv\",\"extends\":\"\",\"requirements\":[\"requirements-reporting.txt\",\"requirements-guardrails.txt\"],\"qualification\":[\"analytics\",\"exports\"]},\"local-mcp\":{\"provider\":\"uv\",\"extends\":\"research\",\"requirements\":[\"scripts/requirements-mcp.txt\"],\"qualification\":[\"mcp\"]}}}")
 m,e:=Decode(good);if e!=nil{t.Fatal(e)};p,e:=m.Resolve("local-mcp");if e!=nil||len(p.Requirements)!=3||len(p.Qualification)!=3{t.Fatal(p,e)}
 for _,bad:=range []string{string(good)+"{}", "{\"schema\":1,\"plugin\":\"equity-research\",\"profiles\":{\"x\":{\"provider\":\"shell\"}}}", "{\"schema\":1,\"plugin\":\"equity-research\",\"profiles\":{\"x\":{\"provider\":\"uv\",\"extends\":\"x\"}}}", "{\"schema\":1,\"plugin\":\"equity-research\",\"extra\":true,\"profiles\":{}}"}{if _,e:=Decode([]byte(bad));e==nil{t.Fatal("accepted",bad)}}
}
