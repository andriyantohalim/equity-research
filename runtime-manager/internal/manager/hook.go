package manager
// Hook is advisory, read-only, and silent unless the user/host explicitly supplies
// both opt-in and relevant selection. Never infer selection from a session start.
func Hook(host,state string,enabled,selected bool)map[string]any{
 out:=map[string]any{}
 if !enabled||!selected{return out}
 action:="Offer Equity Research guided setup if requested; never install from a hook."
 if path,e:=statePath(state);e==nil{if r,e:=readActive(path);e==nil&&r!=nil{action="Recheck the installed Equity Research runtime before analytical use; stored state is advisory."}else if e!=nil{action="Offer Equity Research runtime repair; do not delete or modify state."}}
 if host=="openai"{out["hookSpecificOutput"]=map[string]any{"hookEventName":"SessionStart","additionalContext":action}}
 if host=="copilot"{out["additionalContext"]=action}
 return out
}

 // HookForPackage binds selected-session guidance to the actual installed package.
 // Hooks are optional and advisory, never a substitute for first-use checks.
 func HookForPackage(host,pkg,state string,enabled,selected bool)map[string]any{
  out:=map[string]any{}
  if !enabled||!selected||(host!="openai"&&host!="copilot"){return out}
  status:=InspectReadiness(pkg,state)
  action:="Equity Research readiness: "+status.Status+". "+status.NextAction+" Never provision from a hook."
  if host=="openai"{out["hookSpecificOutput"]=map[string]any{"hookEventName":"SessionStart","additionalContext":action}}
  if host=="copilot"{out["additionalContext"]=action}
  return out
 }
