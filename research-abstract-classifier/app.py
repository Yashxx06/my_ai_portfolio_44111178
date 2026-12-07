import os
import re
import json
import pandas as pd
import streamlit as st
from groq import Groq

st.set_page_config(page_title="Research Abstract Topic Classifier", layout="wide")

# 1. API Key & Client Setup
api_key = st.secrets.get("GROQ_API_KEY") or os.getenv("GROQ_API_KEY")
MODEL_NAME = "openai/gpt-oss-20b"

st.title("📚 Research Abstract Topic Classifier & Literature Survey Assistant")
st.caption("AI-56 | Upload research abstracts, classify topics with fixed taxonomies, and generate citation-verified literature surveys.")

if not api_key or api_key == "gsk_your_real_groq_api_key_here":
    st.error("Missing valid GROQ_API_KEY. Please add your Groq API key to .streamlit/secrets.toml or environment variables.")
    st.stop()

client = Groq(api_key=api_key)

REQUIRED_COLS = ["paper_id", "title", "year", "venue", "abstract", "keywords"]

# 2. CSV Upload & Data Validation
st.sidebar.header("1. Dataset Configuration")
use_default = st.sidebar.checkbox("Load default sample (data/paper_abstracts.csv)", value=True)
uploaded_file = st.sidebar.file_uploader("Or upload paper_abstracts.csv", type=["csv"])

df = None
try:
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
    elif use_default and os.path.exists("data/paper_abstracts.csv"):
        df = pd.read_csv("data/paper_abstracts.csv")
    else:
        st.info("Please upload a CSV file or check the default dataset box.")
        st.stop()

    if df.empty:
        st.error("The uploaded CSV file is empty.")
        st.stop()

    missing_cols = [col for col in REQUIRED_COLS if col not in df.columns]
    if missing_cols:
        st.error(f"Invalid CSV format. Missing required columns: {', '.join(missing_cols)}")
        st.stop()

    # Clean data types
    df["paper_id"] = df["paper_id"].astype(str).str.strip()
    df["keywords"] = df["keywords"].fillna("")
    df["abstract"] = df["abstract"].fillna("")

except Exception as e:
    st.error(f"Error reading CSV file: {e}")
    st.stop()

# 3. Dataset Preview & Pandas Analytics
with st.expander("📊 Dataset Preview & Pandas Statistics (Counts by Year & Venue)", expanded=True):
    st.dataframe(df.head(15), use_container_width=True)
    
    c1, c2, c3 = st.columns(3)
    c1.metric("Total Papers", len(df))
    c2.metric("Unique Venues", df["venue"].nunique())
    c3.metric("Year Span", f"{df['year'].min()} - {df['year'].max()}")

    col_y, col_v = st.columns(2)
    with col_y:
        st.markdown("**Paper Counts by Year (Pandas)**")
        year_counts = df["year"].value_counts().sort_index().reset_index()
        year_counts.columns = ["Year", "Count"]
        st.dataframe(year_counts, hide_index=True, use_container_width=True)
    with col_v:
        st.markdown("**Paper Counts by Venue (Pandas)**")
        venue_counts = df["venue"].value_counts().reset_index()
        venue_counts.columns = ["Venue", "Count"]
        st.dataframe(venue_counts, hide_index=True, use_container_width=True)

# 4. Fixed Taxonomy & Batch Classification
st.sidebar.header("2. Topic Taxonomy")
default_taxonomy = "Machine Learning, Natural Language Processing, Computer Vision, Cybersecurity, Cloud Computing, Software Engineering, Out of Scope"
taxonomy_input = st.sidebar.text_area(
    "Define Fixed Topic Tags (comma-separated):",
    value=default_taxonomy,
    height=120
)
taxonomy_list = [t.strip() for t in taxonomy_input.split(",") if t.strip()]

max_rows = st.sidebar.slider("Number of papers to classify in batch:", min_value=5, max_value=len(df), value=min(15, len(df)))

def classify_paper(row, allowed_tags):
    # Truncate overly long abstracts safely before sending to LLM
    abstract_snippet = str(row["abstract"])[:1500]
    prompt = f"""You are an academic research classifier.
Allowed Taxonomy Tags: {json.dumps(allowed_tags)}

Analyze this paper:
- paper_id: {row['paper_id']}
- title: {row['title']}
- keywords: {row['keywords']}
- abstract: {abstract_snippet}

Rules:
1. Assign 1 to 3 tags STRICTLY from the Allowed Taxonomy Tags list. If none fit, use "Out of Scope" (if in list) or the closest single tag.
2. Write a plain-language summary of approximately 40 words (35-45 words) explaining the paper's core contribution clearly.
3. Return ONLY valid JSON with keys: "paper_id", "tags" (list of strings), and "summary" (string). Do not include markdown formatting."""

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
    )
    raw = response.choices[0].message.content.strip()
    raw = re.sub(r"^```json\s*|\s*```$", "", raw)
    data = json.loads(raw)
    
    # Enforce fixed taxonomy in Python
    valid_tags = [t for t in data.get("tags", []) if t in allowed_tags][:3]
    if not valid_tags:
        valid_tags = [allowed_tags[-1]]
    return valid_tags, data.get("summary", "No summary generated.")

if st.button("🚀 Classify Abstracts & Generate Summaries", type="primary"):
    if not taxonomy_list:
        st.error("Please enter at least one topic tag in the sidebar.")
    else:
        subset = df.head(max_rows).copy()
        results = []
        progress = st.progress(0)
        for idx, (_, row) in enumerate(subset.iterrows()):
            try:
                tags, summary = classify_paper(row, taxonomy_list)
            except Exception as e:
                tags, summary = ["Error"], f"API/Parse Error: {e}"
            results.append({
                "paper_id": row["paper_id"],
                "title": row["title"],
                "year": row["year"],
                "venue": row["venue"],
                "tags": tags,
                "tags_str": ", ".join(tags),
                "summary": summary
            })
            progress.progress((idx + 1) / len(subset))
        st.session_state["classified_df"] = pd.DataFrame(results)
        st.success(f"Classified {len(results)} papers!")

# 5. Tagged Table, Filter & Topic Trend Chart
if "classified_df" in st.session_state:
    cdf = st.session_state["classified_df"]
    st.divider()
    st.subheader("🏷️ Tagged Papers & Topic Trends")

    selected_filter_tag = st.selectbox("Filter tagged papers by topic:", ["All"] + taxonomy_list)
    if selected_filter_tag == "All":
        filtered_cdf = cdf
    else:
        filtered_cdf = cdf[cdf["tags"].apply(lambda t_list: selected_filter_tag in t_list)]

    st.dataframe(
        filtered_cdf[["paper_id", "title", "year", "venue", "tags_str", "summary"]],
        use_container_width=True,
        hide_index=True
    )

    # Topic Trend Chart using Pandas
    st.markdown("**📈 Topic Trend Over Years (Pandas Aggregation)**")
    exploded = cdf.explode("tags")
    trend_pivot = pd.crosstab(exploded["year"], exploded["tags"])
    st.bar_chart(trend_pivot)

    # 6. Literature-Survey Paragraph Generator + Citation Guardrail
    st.divider()
    st.subheader("📝 Citation-Verified Literature Survey Generator")
    survey_tag = st.selectbox("Select a topic tag to synthesize:", taxonomy_list)
    
    # Filter in Pandas BEFORE sending to Groq
    topic_papers = cdf[cdf["tags"].apply(lambda t_list: survey_tag in t_list)]

    if st.button("✍️ Generate Literature Survey Paragraph"):
        if topic_papers.empty:
            st.warning(f"No classified papers found under the tag '{survey_tag}'.")
        else:
            valid_ids = set(df["paper_id"].tolist())
            # Send ONLY needed columns of filtered rows
            context_records = topic_papers[["paper_id", "title", "year", "summary"]].to_dict(orient="records")
            
            survey_prompt = f"""Write a cohesive, academic literature-survey paragraph (100-150 words) synthesizing the papers below for the topic "{survey_tag}".

STRICT RULES:
1. Cite papers ONLY using their exact paper_id in brackets, e.g., [PAP001].
2. Do NOT mention any external papers, external authors, DOIs, or facts not present in the provided JSON.
3. Every single sentence making a claim must cite at least one valid paper_id from the list.

Provided Papers:
{json.dumps(context_records, indent=2)}"""

            try:
                resp = client.chat.completions.create(
                    model=MODEL_NAME,
                    messages=[{"role": "user", "content": survey_prompt}],
                    temperature=0.2,
                )
                paragraph = resp.choices[0].message.content.strip()

                # CRITICAL AI RULE: Validate every cited ID against uploaded CSV
                cited_ids = re.findall(r"\[([A-Za-z0-9_-]+)\]", paragraph)
                invalid_ids = [cid for cid in cited_ids if cid not in valid_ids]

                if not cited_ids:
                    st.error("Validation Failed: The generated survey paragraph did not include any paper_id citations. Output rejected.")
                elif invalid_ids:
                    st.error(f"Hallucination Alert! Output rejected because it cited non-existent IDs: {', '.join(invalid_ids)}")
                else:
                    st.success(f"Citation Check Passed! Verified {len(set(cited_ids))} unique paper_id citation(s): {', '.join(sorted(set(cited_ids)))}")
                    st.markdown(f"> {paragraph}")

            except Exception as e:
                st.error(f"Groq API error during survey generation: {e}")

# 7. Responsible AI Footer
st.divider()
st.caption("⚠️ **Responsible AI Notice:** Summaries and topic tags are AI-generated from uploaded abstracts and may contain interpretive inaccuracies. All literature survey citations are programmatically verified against uploaded `paper_id` records to prevent fabricated references or DOIs. Do not upload confidential or unpublished personal data.")
