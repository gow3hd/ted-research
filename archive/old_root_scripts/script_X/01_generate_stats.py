import json
from pathlib import Path
import numpy as np

METADATA_DIR = Path("synthetic_dataset/metadata")
metadata_file = METADATA_DIR / "all_metadata.json"  # Your full metadata file

with open(metadata_file) as f:
    data = json.load(f)

num_samples = len(data)
avg_tone_errors = np.mean([item["num_errors"] for item in data])
avg_tone_error_rate = np.mean([item["error_rate"] for item in data])

print(f"Total synthetic samples: {num_samples}")
print(f"Average tone errors per sample: {avg_tone_errors:.2f}")
print(f"Average tone error rate per sample: {avg_tone_error_rate:.2%}")
