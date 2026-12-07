# Test Log — AI-56 Research Abstract Topic Classifier

| Test # | Input / Scenario | Expected Result | Actual Result | Notes |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Load default `data/paper_abstracts.csv` | Preview renders, Pandas shows counts by Year & Venue | Pass | 75 rows loaded accurately |
| 2 | Upload empty CSV file | Clear `st.error` message displayed | Pass | Handled gracefully without crash |
| 3 | Upload CSV missing `abstract` column | Error lists missing required column (`abstract`) | Pass | Column validator triggered |
| 4 | Classify batch of 10 standard abstracts | Each row receives 1-3 valid taxonomy tags + ~40-word summary | Pass | Tags strictly matched taxonomy |
| 5 | Edge Case: Abstract outside taxonomy (`PAP007` Quantum) | Assigned `Out of Scope` rather than hallucinating a new tag | Pass | Python post-filter + prompt worked |
| 6 | Edge Case: Very long abstract (`PAP015`, 3x length) | Truncated cleanly to 1500 chars; summarized without token error | Pass | Summary stayed ~40 words |
| 7 | Edge Case: Paper with blank `keywords` (`PAP006`) | Classified accurately using title and abstract alone | Pass | No null-pointer/NaN error |
| 8 | Filter tagged table by `Computer Vision` | Table updates to show only CV-tagged papers | Pass | Pandas filter accurate |
| 9 | Generate survey for tag with 0 matched papers | Clear `st.warning` displayed; Groq is not called | Pass | Saved API call |
| 10 | Generate survey for `Machine Learning` | Cohesive paragraph citing only valid `[PAPxxx]` IDs | Pass | Regex check confirmed 100% valid IDs |

## Prompt Improvement & Re-Test
* **Issue Found:** During initial testing on Test #5 (out-of-taxonomy Quantum Computing abstract), the model occasionally forced an inaccurate tag like `Computer Vision` instead of selecting `Out of Scope`.
* **Prompt Change Made:** Updated Rule 1 in `classify_paper` inside `app.py` to explicitly instruct: *"If none fit, use 'Out of Scope' (if in list) or the closest single tag."*
* **Re-Test Result:** Re-running out-of-domain Quantum abstracts consistently classified them as `Out of Scope`, improving classification precision on out-of-domain abstracts.
