package manager
import("bytes";"strings";"testing")
func TestConfirmation(t *testing.T){
 id:=strings.Repeat("a",64);var out bytes.Buffer
 if Confirm(strings.NewReader("APPROVE "+id+"\n"),&out,id)!=nil{t.Fatal("valid confirmation rejected")}
 for _,s:=range []string{"yes\n","APPROVE "+strings.Repeat("b",64)+"\n","\n"}{if Confirm(strings.NewReader(s),&out,id)==nil{t.Fatal("unbound approval accepted")}}
}
