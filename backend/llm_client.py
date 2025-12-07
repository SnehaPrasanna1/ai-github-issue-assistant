import os
import json
import google.generativeai as genai

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=GOOGLE_API_KEY)

GEMINI_MODEL = os.getenv("GEMINI_MODEL", "models/text-bison-001")

PROMPT_TEMPLATE = """
You are an assistant that reads GitHub issue information (title, body, comments)
and returns a JSON object with the exact structure below.

Requirements:
- Output MUST be valid JSON only.
- Fields:
  - summary: one sentence summary.
  - type: bug, feature_request, documentation, question, or other.
  - priority_score: integer 1-5 and a short justification (in one string).
  - suggested_labels: 2-3 short labels in an array.
  - potential_impact: one sentence impact explanation.

INPUT:
Title:
{title}

Body:
{body}

Comments:
{comments}

Respond with JSON only.
"""

def build_prompt(title: str, body: str, comments: list):
    comments_text = ""
    max_chars = 3000
    for c in comments:
        snippet = f"- {c.get('user','')}: {c.get('body','')}\n"
        if len(comments_text) + len(snippet) > max_chars:
            comments_text += "\n- ... (comments truncated) ..."
            break
        comments_text += snippet
    return PROMPT_TEMPLATE.format(title=title, body=body, comments=comments_text)

def call_gemini(prompt: str):
    response = genai.generate_text(
        model=GEMINI_MODEL,
        prompt=prompt,
        max_output_tokens=500
    )

    text = response.text

    try:
        return json.loads(text)
    except:
        import re
        m = re.search(r"\{.*\}", text, re.S)
        if m:
            return json.loads(m.group(0))
        raise RuntimeError("Failed to parse JSON from LLM output")