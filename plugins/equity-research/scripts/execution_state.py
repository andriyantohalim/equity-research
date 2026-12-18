"""Ordered execution evidence states. A state label alone never qualifies a run."""
SESSION=("requested","inputs_validated","runtime_qualified","engines_verified")
REPORT=("requested","scope_permitted","quality_checked","engines_verified","artifact_created","artifact_reopened")

def advance(history,target,sequence):
    if not isinstance(history,list) or not history or history!=list(sequence[:len(history)]):
        raise ValueError("Invalid or terminal execution history")
    if target=="blocked":
        history.append(target)
    elif len(history)<len(sequence) and target==sequence[len(history)]:
        history.append(target)
    else:
        raise ValueError("Skipped or unexpected execution transition")
    return history

def require_complete(history,sequence):
    if history!=list(sequence):
        raise ValueError("Incomplete execution evidence")
    return True
