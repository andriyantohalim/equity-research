package manager

import(
 "bufio"
 "bytes"
 "context"
 "encoding/json"
 "errors"
 "io"
 "os"
 "os/exec"
 "path/filepath"
 "strings"
 "time"
)
type BackendLaunch struct{Python,Script,State string; Env []string}
func BackendCandidate(ctx context.Context,pkg,state string,runner Runner)(BackendLaunch,error){
 var launch BackendLaunch
 root,e:=canonicalDir(pkg);if e!=nil{return launch,e}
 dest,e:=statePath(state);if e!=nil||within(root,dest)||within(dest,root){return launch,errors.New("unsafe runtime state")}
 if _,e=os.Lstat(filepath.Join(dest,"install.lock"));!os.IsNotExist(e){return launch,errors.New("runtime transaction pending")}
 r,e:=readActive(dest);if e!=nil||r==nil{return launch,errors.New("setup required")}
 digest,e:=PackageDigest(root);if e!=nil||digest!=r.PackageSHA256{return launch,errors.New("package changed")}
 checks:=map[string]bool{};for _,k:=range r.Checks{checks[k]=true}
 for _,k:=range []string{"locked_packages","analytics","exports","mcp"}{if !checks[k]{return launch,errors.New("local MCP qualification required")}}
 // The same-user state is advisory. Verify its current environment and lock,
 // not arbitrary executable paths supplied by a caller.
 dirs:=[]string{filepath.Join(dest,"environments"),filepath.Join(dest,"environments",r.Environment)}
 folder:=dirs[1];venv:=filepath.Join(folder,"venv");dirs=append(dirs,venv,filepath.Join(dest,"python"),filepath.Join(dest,"bin"),filepath.Join(dest,"cache"))
 for _,d:=range dirs{i,e:=os.Lstat(d);if e!=nil||!i.IsDir()||i.Mode()&os.ModeSymlink!=0{return launch,errors.New("invalid managed directory")}}
 lockPath:=filepath.Join(folder,"requirements.lock")
 i,e:=os.Lstat(lockPath);if e!=nil||!i.Mode().IsRegular(){return launch,errors.New("invalid runtime lock")}
 lock,e:=readBounded(lockPath,2<<20);if e!=nil{return launch,e}
 rows,e:=ParseLock(lock);if e!=nil{return launch,e}
 if _,ok:=rows["mcp"];!ok{return launch,errors.New("MCP missing from lock")}
 entries,e:=os.ReadDir(filepath.Join(dest,"bin"));if e!=nil||len(entries)>64{return launch,errors.New("invalid uv inventory")}
 matched:=false
 for _,entry:=range entries{
  h:=strings.TrimSuffix(strings.TrimPrefix(entry.Name(),"uv-"),".exe")
  if !strings.HasPrefix(entry.Name(),"uv-")||!digestPattern.MatchString(h)||!entry.Type().IsRegular(){continue}
  p:=Plan{Platform:platform(),Python:r.Python,UV:Input{SHA256:h},Lock:Input{SHA256:Digest(lock)}}
  if dependencyID(p)!=r.DependencySHA256{continue}
  if _,e=verifyInput(Input{filepath.Join(dest,"bin",entry.Name()),h},128<<20);e==nil{matched=true;break}
 }
 if !matched{return launch,errors.New("dependency identity changed")}
 python:=venvPython(venv);actual,e:=filepath.EvalSymlinks(python)
 if e!=nil||(!within(folder,actual)&&!within(filepath.Join(dest,"python"),actual)){return launch,errors.New("invalid managed interpreter")}
 env:=cleanEnv(dest,filepath.Join(dest,"python"),filepath.Join(dest,"cache"))
 version,e:=runner.Run(ctx,python,[]string{"-I","-c","import sys; print('.'.join(map(str,sys.version_info[:3])))"},env,dest)
 if e!=nil||version!=r.Python{return launch,errors.New("interpreter changed")}
 expected,_:=json.Marshal(rows)
 code:="import importlib.metadata as m,json,sys; wanted=json.loads(sys.argv[1]); assert all(m.version(k)==v for k,v in wanted.items())"
 if _,e=runner.Run(ctx,python,[]string{"-I","-B","-c",code,string(expected)},env,dest);e!=nil{return launch,e}
 // Full exports and MCP were checked at apply; execute a fresh synthetic core check
 // at startup. The backend independently verifies each analytical artifact.
 result,e:=runner.Run(ctx,python,[]string{"-E","-s","-B",filepath.Join(root,"scripts","runtime_qualification.py")},env,dest)
 var q struct{Core bool `json:"core_qualified"`;Digest string `json:"fundamentals_sha256"`}
 if e!=nil||json.Unmarshal([]byte(result),&q)!=nil||!q.Core||!digestPattern.MatchString(q.Digest){return launch,errors.New("fresh qualification failed")}
 now,e:=PackageDigest(root);if e!=nil||now!=digest{return launch,errors.New("package changed during qualification")}
 return BackendLaunch{python,filepath.Join(root,"scripts","equity_mcp_server.py"),dest,env},nil
}
func Serve(ctx context.Context,pkg,state string,in io.Reader,out,errout io.Writer)error{
 probe,cancel:=context.WithTimeout(ctx,30*time.Second)
 launch,e:=BackendCandidate(probe,pkg,state,NativeRunner{});cancel()
 if e!=nil{return diagnostic(in,out,func()Readiness{return InspectReadiness(pkg,state)})}
 // Relay bytes only; the actual Python MCP server owns tool schemas and execution.
 cmd:=exec.CommandContext(ctx,launch.Python,"-E","-s","-B",launch.Script)
 cmd.Dir=launch.State;cmd.Env=launch.Env;cmd.Stdin=in;cmd.Stdout=out;cmd.Stderr=errout
 return cmd.Run()
}
type rpcRequest struct{JSONRPC string `json:"jsonrpc"`;ID json.RawMessage `json:"id"`;Method string `json:"method"`;Params json.RawMessage `json:"params"`}
func Diagnostic(in io.Reader,out io.Writer)error{return diagnostic(in,out,func()Readiness{return InspectReadiness("","")})}
func diagnostic(in io.Reader,out io.Writer,status func()Readiness)error{
 scan:=bufio.NewScanner(in);scan.Buffer(make([]byte,4096),2<<20)
 enc:=json.NewEncoder(out);negotiated:=false;initialized:=false
 tool:=func(name,desc string)map[string]any{return map[string]any{"name":name,"description":desc,"inputSchema":map[string]any{"type":"object","properties":map[string]any{},"additionalProperties":false}}}
 for scan.Scan(){
  var r rpcRequest
  if json.Unmarshal(scan.Bytes(),&r)!=nil||r.JSONRPC!="2.0"||r.Method==""{if e:=enc.Encode(map[string]any{"jsonrpc":"2.0","id":nil,"error":map[string]any{"code":-32600,"message":"Invalid Request"}});e!=nil{return e};continue}
  if len(r.ID)==0{
   if r.Method=="notifications/initialized"&&negotiated{initialized=true}
   continue
  }
  if !validRPCID(r.ID){if e:=enc.Encode(map[string]any{"jsonrpc":"2.0","id":nil,"error":map[string]any{"code":-32600,"message":"Invalid request ID"}});e!=nil{return e};continue}
  reply:=map[string]any{"jsonrpc":"2.0","id":r.ID}
  fail:=func(code int,message string){reply["error"]=map[string]any{"code":code,"message":message}}
  switch r.Method{
  case "initialize":
   if negotiated{fail(-32600,"Already initialized");break}
   var p struct{Version string `json:"protocolVersion"`};if json.Unmarshal(r.Params,&p)!=nil||p.Version==""{fail(-32602,"Invalid params");break}
   version:=p.Version;switch version{case "2024-11-05","2025-03-26","2025-06-18","2025-11-25":default:version="2025-11-25"}
   negotiated=true;reply["result"]=map[string]any{"protocolVersion":version,"capabilities":map[string]any{"tools":map[string]any{}},"serverInfo":map[string]any{"name":"equity-research-setup","version":"0.1.0"}}
  case "ping":reply["result"]=map[string]any{}
  case "tools/list":
   if !initialized{fail(-32002,"Initialize first");break}
   reply["result"]=map[string]any{"tools":[]any{tool("runtime_status","Read-only native setup diagnostics"),tool("setup_status","Explain required user-approved setup")}}
  case "tools/call":
   if !initialized{fail(-32002,"Initialize first");break}
   var p struct{Name string `json:"name"`;Arguments map[string]any `json:"arguments"`}
   if json.Unmarshal(r.Params,&p)!=nil||len(p.Arguments)>0{fail(-32602,"Invalid params");break}
   if p.Name!="runtime_status"&&p.Name!="setup_status"{fail(-32602,"SETUP_REQUIRED: research tools unavailable; use guided setup");break}
   payload:=status()
   b,_:=json.Marshal(payload);reply["result"]=map[string]any{"content":[]any{map[string]any{"type":"text","text":string(b)}}}
  default:fail(-32601,"Method not found")
  }
  if e:=enc.Encode(reply);e!=nil{return e}
 }
 return scan.Err()
}

func validRPCID(id json.RawMessage)bool{
 // MCP request IDs are strings or integers, not null, arrays, booleans or fractions.
 if len(id)==0{return false}
 var value any;d:=json.NewDecoder(bytes.NewReader(id));d.UseNumber()
 if d.Decode(&value)!=nil{return false}
 switch v:=value.(type){case string:return len(v)<=256;case json.Number:_,e:=v.Int64();return e==nil}
 return false
}
