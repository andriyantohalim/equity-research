package manager
import("bytes";"context";"strings";"testing")
func TestDiagnosticProtocol(t *testing.T){
 in:=strings.NewReader("{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"initialize\",\"params\":{\"protocolVersion\":\"2025-03-26\"}}\n{\"jsonrpc\":\"2.0\",\"method\":\"notifications/initialized\"}\n{\"jsonrpc\":\"2.0\",\"id\":2,\"method\":\"tools/list\"}\n{\"jsonrpc\":\"2.0\",\"id\":3,\"method\":\"tools/call\",\"params\":{\"name\":\"setup_status\"}}\n{\"jsonrpc\":\"2.0\",\"id\":4,\"method\":\"tools/call\",\"params\":{\"name\":\"generate_report\"}}\n")
 var out bytes.Buffer
 if e:=Serve(context.Background(),"","",in,&out,&out);e!=nil{t.Fatal(e)}
 if strings.Count(out.String(),"\n")!=4||!strings.Contains(out.String(),"setup_required")||!strings.Contains(out.String(),"SETUP_REQUIRED"){t.Fatal(out.String())}
}

func TestDiagnosticHandshakeAndIDValidation(t *testing.T){
 in:=strings.NewReader("{\"jsonrpc\":\"2.0\",\"id\":true,\"method\":\"ping\"}\n{\"jsonrpc\":\"2.0\",\"id\":1,\"method\":\"initialize\",\"params\":{\"protocolVersion\":\"2025-11-25\"}}\n{\"jsonrpc\":\"2.0\",\"id\":2,\"method\":\"tools/list\"}\n{\"jsonrpc\":\"2.0\",\"method\":\"notifications/initialized\"}\n{\"jsonrpc\":\"2.0\",\"id\":3,\"method\":\"tools/list\"}\n{\"jsonrpc\":\"2.0\",\"id\":4,\"method\":\"initialize\",\"params\":{\"protocolVersion\":\"2025-11-25\"}}\n")
 var out bytes.Buffer
 if e:=Diagnostic(in,&out);e!=nil{t.Fatal(e)}
 if strings.Count(out.String(),"\n")!=5||!strings.Contains(out.String(),"Invalid request ID")||!strings.Contains(out.String(),"Initialize first")||!strings.Contains(out.String(),"Already initialized")||!strings.Contains(out.String(),"runtime_status"){t.Fatal(out.String())}
}
