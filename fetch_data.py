"""Download when pull requests were opened and merged, for a few public product teams.

Usage: python fetch_data.py      (needs the GitHub CLI, signed in)
Saves dates only: no names, titles or code.
"""
import csv
import json
import shutil
import subprocess
from pathlib import Path

REPOS = ["growthbook/growthbook", "lightdash/lightdash", "umami-software/umami",
         "plausible/analytics", "Openpanel-dev/openpanel", "openreplay/openreplay"]
START, END = "2025-01-06", "2026-11-29"  # Monday to Sunday: 99 full weeks
GH = shutil.which("gh") or r"C:\Program Files\GitHub CLI\gh.exe"
QUERY = """query($owner:String!,$name:String!,$after:String){repository(owner:$owner,name:$name){
 pullRequests(states:MERGED,first:100,after:$after,orderBy:{field:UPDATED_AT,direction:DESC}){
  pageInfo{hasNextPage endCursor} nodes{number createdAt mergedAt updatedAt author{__typename}}}}}"""


def merged(repo):
    owner, name = repo.split("/")
    after = None
    while True:
        args = [GH, "api", "graphql", "-f", f"query={QUERY}", "-f", f"owner={owner}", "-f", f"name={name}"]
        if after:
            args += ["-f", f"after={after}"]
        result = subprocess.run(args, capture_output=True, encoding="utf-8")
        if result.returncode:
            raise SystemExit(f"{repo}: {result.stderr}")
        page = json.loads(result.stdout)["data"]["repository"]["pullRequests"]
        for pr in page["nodes"]:
            human = (pr["author"] or {}).get("__typename") != "Bot"
            if human and START <= pr["mergedAt"][:10] <= END:
                yield repo, pr["number"], pr["createdAt"][:10], pr["mergedAt"][:10]
        # A PR is updated when it merges, so nothing after this point merged since START.
        if not page["pageInfo"]["hasNextPage"] or page["nodes"][-1]["updatedAt"][:10] < START:
            return
        after = page["pageInfo"]["endCursor"]


def main():
    rows = []
    for repo in REPOS:
        found = sorted(set(merged(repo)), key=lambda r: r[1])
        print(f"{repo}: {len(found):,}", flush=True)
        rows += found
    path = Path(__file__).resolve().parent / "data" / "merged_prs.csv"
    with path.open("w", newline="", encoding="utf-8") as f:
        csv.writer(f).writerows([("team", "number", "opened", "merged"), *rows])
    print(f"Saved {len(rows):,} items")


if __name__ == "__main__":
    main()
