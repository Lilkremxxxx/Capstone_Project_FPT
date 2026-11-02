import pandas as pd
import json
import logging
from pathlib import Path
import pyarrow.parquet as pq

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

def default_json(o):
    if hasattr(o, "tolist"):
        return o.tolist()
    return str(o)

def standardize_file(file_path: Path):
    logging.info(f"Loading {file_path}...")
    df = pd.read_parquet(file_path)
    logging.info(f"Original top-level columns: {len(df.columns)}")
    pf_before = pq.ParquetFile(file_path)
    logging.info(f"Original physical leaf columns: {pf_before.metadata.num_columns}")

    nested_cols = ["provenance_spans", "catalysts", "market_context", "labels", "metadata"]
    for col in nested_cols:
        if col in df.columns:
            logging.info(f"Serializing column '{col}' to JSON string...")
            df[col] = df[col].apply(
                lambda x: json.dumps(x, ensure_ascii=False, default=default_json) if isinstance(x, (dict, list)) else (x if isinstance(x, str) else "")
            )

    logging.info(f"Overwriting {file_path} with clean 1-to-1 schema...")
    df.to_parquet(file_path, index=False)

    pf_after = pq.ParquetFile(file_path)
    logging.info(f"Updated top-level columns: {len(df.columns)}")
    logging.info(f"Updated physical leaf columns: {pf_after.metadata.num_columns}")
    assert len(df.columns) == pf_after.metadata.num_columns, "Top-level and physical column counts must match!"
    print(f"SUCCESS: {file_path.name} now has exactly {pf_after.metadata.num_columns} flat columns (No Struct Expansion)!")

if __name__ == "__main__":
    standardize_file(Path("data/enriched_news_v2.parquet"))
    standardize_file(Path("data/train_ready_useful_news_v2.parquet"))
