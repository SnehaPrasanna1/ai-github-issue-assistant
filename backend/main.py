from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from github_client import parse_repo_url, fetch_issue
from llm_client import build_prompt, call_gemini

app = FastAPI(title="AI GitHub Issue Assistant")

class AnalyzeRequest(BaseModel):
    repo_url: str
    issue_number: int

@app.post("/analyze_issue")
def analyze_issue(req: AnalyzeRequest):
    try:
        owner, repo = parse_repo_url(req.repo_url)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

    try:
        issue = fetch_issue(owner, repo, req.issue_number)
    except RuntimeError as e:
        raise HTTPException(status_code=502, detail=str(e))

    title = issue.get("title", "")
    body = issue.get("body", "")
    comments = issue.get("comments", [])

    if not title and not body:
        raise HTTPException(status_code=400, detail="Issue has no title or body to analyze.")

    prompt = build_prompt(title, body, comments)

    try:
        result = call_gemini(prompt)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"LLM call failed: {e}")

    return {
        "repo": f"{owner}/{repo}",
        "issue_number": req.issue_number,
        "analysis": result
    }