package software
import("context";"encoding/json";"strings";"testing")
type fakeRunner func(context.Context,string,[]string,[]string)(string,error)
func(f fakeRunner)Run(c context.Context,b string,a,e []string)(string,error){return f(c,b,a,e)}
func TestDockerPlanAndOwnership(t *testing.T){
 req:=DockerRequest{"docker",strings.Repeat("a",64),"unix:///var/run/docker.sock","example/tool@sha256:"+strings.Repeat("b",64),strings.Repeat("c",32),"start",""}
 p,e:=dockerArgs(req,"linux");if e!=nil{t.Fatal(e)}
 args:=strings.Join(p.Args," ");for _,s:=range []string{"--pull=never","--network none","--read-only","--cap-drop ALL","--user 10001:10001"}{if !strings.Contains(args,s){t.Fatal(args)}}
 if strings.Contains(args,"--privileged")||strings.Contains(args,"--publish"){t.Fatal(args)}
 calls:=0
 runner:=fakeRunner(func(_ context.Context,_ string,a,_ []string)(string,error){calls++;if calls==1{return "linux",nil};return "[]",nil})
 if _,e=executeDocker(context.Background(),p,runner);e==nil||calls!=2{t.Fatal("unverified image started")}
 req.Action="stop";req.ContainerID=strings.Repeat("d",64);p,e=dockerArgs(req,"linux");if e!=nil{t.Fatal(e)}
 calls=0;runner=fakeRunner(func(_ context.Context,_ string,a,_ []string)(string,error){calls++;if calls==1{return "linux",nil};b,_:=json.Marshal(ContainerObservation{ID:req.ContainerID,Name:"/wrong",Image:req.Image,Labels:map[string]string{}});return string(b),nil})
 if _,e=executeDocker(context.Background(),p,runner);e==nil||calls!=2{t.Fatal("unowned container stopped")}
 req.Endpoint="tcp://remote:2375";if _,e=dockerArgs(req,"linux");e==nil{t.Fatal("remote daemon accepted")}
}
