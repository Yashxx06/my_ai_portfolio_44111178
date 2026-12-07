import os
import random
import pandas as pd

os.makedirs("data", exist_ok=True)

topics_data = [
    ("Machine Learning", "Gradient Boosting", "Tabular Data Classification", "We propose an optimized gradient boosting framework that reduces training overhead on high-dimensional tabular datasets while preserving predictive accuracy across benchmark evaluations."),
    ("Natural Language Processing", "Transformer Attention", "Low-Resource Translation", "This paper introduces a sparse cross-attention mechanism tailored for low-resource machine translation, demonstrating significant BLEU score improvements without increasing parameter count."),
    ("Computer Vision", "Vision Transformers", "Medical Image Segmentation", "We present a hybrid convolutional-transformer architecture for automated tumor segmentation in MRI scans, achieving state-of-the-art Dice similarity scores on clinical datasets."),
    ("Cybersecurity", "Zero-Trust Architecture", "IoT Intrusion Detection", "This study evaluates a lightweight anomaly detection pipeline deployed at the network edge to mitigate distributed denial-of-service attacks in consumer IoT ecosystems."),
    ("Cloud Computing", "Serverless Scheduling", "Cold-Start Latency", "We analyze container pre-warming heuristics in multi-tenant serverless platforms, reducing p99 cold-start latency by 42% under bursty microservice workloads."),
    ("Software Engineering", "Automated Program Repair", "Static Analysis", "This work combines static taint analysis with neural code synthesis to automatically generate verified patches for null-pointer exceptions in enterprise Java repositories."),
    ("Edge Case - Quantum", "Quantum Error Correction", "Surface Codes", "We investigate topological surface code thresholds under biased depolarizing noise models for fault-tolerant superconducting quantum processors."),
]

venues = ["NeurIPS", "ACL", "CVPR", "IEEE S&P", "USENIX ATC", "ICSE", "AAAI", "ICML"]
years = [2020, 2021, 2022, 2023, 2024, 2025]

rows = []
random.seed(42)
for i in range(1, 76):
    topic, tech, domain, base_abstract = random.choice(topics_data)
    year = random.choice(years)
    venue = random.choice(venues)
    paper_id = f"PAP{i:03d}"
    title = f"Advances in {tech} for {domain}: Study #{i}"
    
    # Edge case 1: Very long abstract every 15th row
    if i % 15 == 0:
        abstract = (base_abstract + " Furthermore, extensive ablation studies across twelve cross-domain benchmarks confirm the statistical robustness of our formulation under distribution shift, noisy labels, and constrained compute budgets. ") * 3
    else:
        abstract = base_abstract

    # Edge case 2: Blank keywords every 6th row
    keywords = "" if i % 6 == 0 else f"{tech}, {domain}, {topic}"

    rows.append({
        "paper_id": paper_id,
        "title": title,
        "year": year,
        "venue": venue,
        "abstract": abstract.strip(),
        "keywords": keywords
    })

df = pd.DataFrame(rows)
df.to_csv("data/paper_abstracts.csv", index=False, encoding="utf-8")
print("Success! Created 75 records in data/paper_abstracts.csv")
