"""Read-only release hygiene inventory. Never deletes branches, worktrees or history."""
import argparse
import json
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def inventory(root=ROOT, base="main"):
    def git(*args):
        return subprocess.check_output(["git","-C",str(root),*args],text=True).strip()
    revision=git("rev-parse","HEAD")
    base_sha=git("rev-parse","--verify",base+"^{commit}")
    refs=git("for-each-ref","--format=%(refname)%09%(objectname)","refs/heads","refs/remotes")
    merged=set(git("for-each-ref","--merged="+base_sha,"--format=%(refname)","refs/heads","refs/remotes").splitlines())
    branches=[]
    for line in refs.splitlines():
        name,sha=line.split("\t",1)
        behind,ahead=map(int,git("rev-list","--left-right","--count",base_sha+"..."+sha).split())
        branches.append({"ref":name,"sha":sha,"merged_into_base":name in merged,"ahead":ahead,"behind":behind,"disposition":"review_only"})
    # Do not expose worktree locations, usernames, or changed file names in shareable output.
    raw=git("worktree","list","--porcelain")
    worktrees=[]
    for block in raw.split("\n\n"):
        if not block:
            continue
        fields=block.splitlines()
        path=next((line[9:] for line in fields if line.startswith("worktree ")),None)
        branch=next((line[7:] for line in fields if line.startswith("branch ")),None)
        try:
            dirty=bool(subprocess.check_output(["git","-C",path,"status","--porcelain","--untracked-files=normal"],text=True))
        except (OSError,subprocess.CalledProcessError,TypeError):
            dirty=None
        worktrees.append({"branch":branch,"dirty":dirty,"locked":any(x.startswith("locked") for x in fields)})
    license_present=any((root/name).is_file() for name in ("LICENSE","LICENSE.md","LICENSE.txt"))
    return {"revision":revision,"base":base_sha,"checkout_clean":not bool(git("status","--porcelain","--untracked-files=normal")),
            "branches":branches,"worktrees":worktrees,"tags":git("tag","--list").splitlines(),
            "license_file_present":license_present,"history_review":"required","licensing_review":"required",
            "scope":"Local read-only inventory. Remote refs may be stale; PRs, secrets, licenses and history need independent review."}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base",default="main")
    parser.add_argument("--out",required=True)
    args=parser.parse_args()
    try:
        result=inventory(base=args.base)
        with Path(args.out).open("x",encoding="utf-8") as out:
            json.dump(result,out,indent=2)
        return 0
    except (ValueError,OSError,subprocess.CalledProcessError):
        print("Repository inventory blocked")
        return 2

if __name__=="__main__":
    raise SystemExit(main())
