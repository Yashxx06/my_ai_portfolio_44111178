# Research Abstract Topic Classifier (AI-56)

## Problem & Dataset Source
Students conducting literature surveys often struggle to filter hundreds of research papers manually. This application lets users upload a structured CSV (`paper_abstracts.csv`) of research abstracts, automatically assigns 1–3 topic tags from a custom fixed taxonomy, generates ~40-word plain-language summaries, visualizes topic trends over time, and synthesizes citation-verified literature survey paragraphs.
* **Dataset:** `data/paper_abstracts.csv` (75 synthetic academic records across 6 CS domains plus out-of-scope edge cases, containing `paper_id`, `title`, `year`, `venue`, `abstract`, and `keywords`).

## AI Workflow & Prompts
1. **Validation & Pandas Analytics:** Validates required CSV columns and computes paper counts by year and venue using `pandas`.
2. **Batch Tagging & Summarization:** Sends individual paper metadata (truncated safely to 1,500 characters) to Groq to extract 1–3 tags from the user's fixed taxonomy and generate a ~40-word summary.
3. **Pandas Filtering & Trend Chart:** Filters tagged papers by topic and plots publication trends by year via `pd.crosstab`.
4. **Citation-Verified Survey Generation:** Sends only the filtered subset's summaries to Groq to draft a literature survey paragraph, followed by a Python regex check verifying that every `[PAPxxx]` citation exists in the uploaded CSV.

## Model Used
* `openai/gpt-oss-20b` via Groq API.

## Test Results Summary
* Executed 10 test cases in `test-log.md` covering normal classification, empty/malformed CSV uploads, blank keywords, 3x-length abstracts, out-of-taxonomy papers, and citation validation. **10/10 tests passed.**

## Prompt Improvement & Re-Test
* **Change:** Added explicit fallback instructions in `classify_paper` (`If none fit, use "Out of Scope"`).
* **Outcome:** Eliminated false-positive topic assignments on out-of-domain Quantum Computing abstracts upon re-testing.

## Responsible AI Checks
* **No Fabricated References or DOIs:** Every `[paper_id]` cited in the literature survey is programmatically validated against the uploaded CSV; paragraphs with unverified IDs or missing citations are automatically rejected.
* **Human Verification:** Manually audited 10 classified abstracts against human judgment to verify tag accuracy and summary faithfulness.
* **Privacy:** Uses synthetic data only; no confidential or personal data is uploaded, and API keys are isolated in `.streamlit/secrets.toml`.

## Live App Link
* **Streamlit Community Cloud:** [Paste Your Live URL Here After Deployment]
