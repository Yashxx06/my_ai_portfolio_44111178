# AI Prompts Used in `app.py` (AI-56)

## 1. Topic Classification & 40-Word Summary Prompt
```text
You are an academic research classifier.
Allowed Taxonomy Tags: {allowed_tags}

Analyze this paper:
- paper_id: {paper_id}
- title: {title}
- keywords: {keywords}
- abstract: {abstract_snippet}

Rules:
1. Assign 1 to 3 tags STRICTLY from the Allowed Taxonomy Tags list. If none fit, use "Out of Scope" (if in list) or the closest single tag.
2. Write a plain-language summary of approximately 40 words (35-45 words) explaining the paper's core contribution clearly.
3. Return ONLY valid JSON with keys: "paper_id", "tags" (list of strings), and "summary" (string). Do not include markdown formatting.
```

## 2. Citation-Verified Literature Survey Prompt
```text
Write a cohesive, academic literature-survey paragraph (100-150 words) synthesizing the papers below for the topic "{survey_tag}".

STRICT RULES:
1. Cite papers ONLY using their exact paper_id in brackets, e.g., [PAP001].
2. Do NOT mention any external papers, external authors, DOIs, or facts not present in the provided JSON.
3. Every single sentence making a claim must cite at least one valid paper_id from the list.

Provided Papers:
{context_records_json}
```
