import json
import pandas as pd
from pathlib import Path

raw_jobs_path = Path("data/raw_jobs")

jobs = []

for file in raw_jobs_path.glob("*.json"):
    with open(file, "r", encoding="utf-8") as f:
        data = json.load(f)
        jobs.append(data)

df = pd.DataFrame(jobs)

print(df.head())

df.to_csv("outputs/jobs_dataset.csv", index=False)

print("Dataset exported successfully.")