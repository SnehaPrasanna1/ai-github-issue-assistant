

import os
import requests
from urllib.parse import urlparse

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN") # optional but recommended

def parse_repo_url(repo_url: str):
    if repo_url.startswith("git@"):
        parts = repo_url.split(":")[-1].replace(".git", "").split("/")
        if len(parts) >= 2:
            return parts[0], parts[1]
    else:
        parsed = urlparse(repo_url)
        path = parsed.path.strip("/")
        parts = path.split("/")
        if len(parts) >= 2:
            return parts[0], parts[1]
    raise ValueError("Invalid GitHub repo URL. Expected https://github.com/owner/repo")

def fetch_issue(owner: str, repo: str, issue_number: int):
    headers = {}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"token {GITHUB_TOKEN}"

    session = requests.Session()
    session.headers.update({"Accept": "application/vnd.github+json", **headers})

    base = f"https://api.github.com/repos/{owner}/{repo}"

    issue_resp = session.get(f"{base}/issues/{issue_number}")
    if issue_resp.status_code != 200:
        raise RuntimeError(f"GitHub API error: {issue_resp.status_code} {issue_resp.text}")

    issue_json = issue_resp.json()
    title = issue_json.get("title", "")
    body = issue_json.get("body", "")

    comments_url = issue_json.get("comments_url")
    comments = []

    if comments_url:
        page = 1
        while True:
            resp = session.get(comments_url, params={"page": page, "per_page": 100})
            if resp.status_code != 200:
                break
            batch = resp.json()
            if not batch:
                break
            for c in batch:
                comments.append({
                    "user": c.get("user", {}).get("login"),
                    "body": c.get("body"),
                    "created_at": c.get("created_at")
                })
            if len(batch) < 100:
                break
            page += 1

    return {"title": title, "body": body, "comments": comments}