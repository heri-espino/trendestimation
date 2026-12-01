"""One-time, inventory-scoped branch retirement; no scientific source changes."""
from __future__ import annotations
import argparse
import json
import os
import subprocess
import time
from pathlib import Path

from cleanup_old_branches import GitHubAPI

def eligible(row, live, excluded):
    name = row["branch"]
    branch = live.get(name)
    return (name != "main" and name not in excluded and branch is not None
            and not branch.get("protected", False)
            and branch["commit"]["sha"] == row["sha"])

def tag_exact(api, name, sha):
    existing = api.tag_sha(name)
    if existing is None:
        api.request("POST", "git/refs", {"ref": "refs/tags/" + name, "sha": sha})
        time.sleep(1.1)
    if api.tag_sha(name) != sha:
        raise RuntimeError("Archive tag differs from audited SHA")

def delete_with_leases(rows):
    leases = ["--force-with-lease=refs/heads/" + r["branch"] + ":" + r["sha"] for r in rows]
    refspecs = [":refs/heads/" + r["branch"] for r in rows]
    subprocess.run(["git", "push", "--atomic", *leases, "origin", *refspecs], check=True)

def live_state(api):
    live = {b["name"]: b for b in api.paginate("branches")}
    open_prs = api.paginate("pulls?state=open")
    excluded = {p["head"]["ref"] for p in open_prs}
    for status in ("queued", "in_progress", "waiting", "requested", "pending"):
        page = 1
        while True:
            data, _ = api.request("GET", f"actions/runs?status={status}&per_page=100&page={page}")
            runs = data["workflow_runs"]
            excluded.update(run["head_branch"] for run in runs if run.get("head_branch"))
            if len(runs) < 100:
                break
            page += 1
    return live, excluded

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--inventory", default="notes/branch-consolidation-inventory.json")
    parser.add_argument("--output", default="build/branch-consolidation-report.json")
    args = parser.parse_args()
    inventory = json.loads(Path(args.inventory).read_text(encoding="utf-8"))
    repo = os.environ["GITHUB_REPOSITORY"]
    if inventory["repository"] != repo or os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise RuntimeError("Wrong repository or ref")
    api = GitHubAPI(repo, os.environ["GITHUB_TOKEN"])
    live, excluded = live_state(api)
    report = []
    dest = Path(args.output)
    dest.parent.mkdir(parents=True, exist_ok=True)
    def save():
        dest.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    staged = []
    for row in inventory["branches"]:
        result = dict(row, status="skipped_not_eligible")
        report.append(result)
        if not eligible(row, live, excluded):
            if row["branch"] not in live and api.tag_sha(row["branch"]) == row["sha"]:
                result["status"] = "already_archived"
            save()
            continue
        result["status"] = "planned"
        if args.apply:
            try:
                tag_exact(api, row["branch"], row["sha"])
                result["status"] = "tag_verified"
                staged.append(result)
            except Exception as exc:
                result.update(status="failed", error=str(exc))
        save()
    if args.apply:
        for start in range(0, len(staged), 10):
            live, excluded = live_state(api)
            batch = []
            for row in staged[start:start+10]:
                if eligible(row, live, excluded) and api.tag_sha(row["branch"]) == row["sha"]:
                    batch.append(row)
                else:
                    row["status"] = "skipped_changed_or_active"
            if batch:
                try:
                    delete_with_leases(batch)
                    current = {b["name"] for b in api.paginate("branches")}
                    for row in batch:
                        row["status"] = "deleted" if row["branch"] not in current and api.tag_sha(row["branch"]) == row["sha"] else "failed_verification"
                except Exception as exc:
                    for row in batch:
                        row.update(status="failed", error=str(exc))
            save()
    counts = {}
    for row in report:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    print(json.dumps(counts, sort_keys=True))
    return int(any(r["status"].startswith("failed") for r in report))

if __name__ == "__main__":
    raise SystemExit(main())
