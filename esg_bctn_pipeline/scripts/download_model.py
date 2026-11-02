import os
import sys
import time
from pathlib import Path
from huggingface_hub import hf_hub_download

# Optimize download
os.environ["HF_HUB_ENABLE_HF_TRANSFER"] = "1"

REPO_ID = "Qwen/Qwen2.5-VL-7B-Instruct"
SHARDS = [
    "model-00001-of-00005.safetensors",
    "model-00002-of-00005.safetensors",
    "model-00003-of-00005.safetensors",
    "model-00004-of-00005.safetensors",
    "model-00005-of-00005.safetensors"
]

def main():
    print(f"=== Starting sequential download of {REPO_ID} ===")
    total_start = time.time()
    
    for idx, shard in enumerate(SHARDS, 1):
        print(f"\n[{idx}/{len(SHARDS)}] Downloading shard: {shard}...", flush=True)
        max_retries = 5
        success = False
        
        for attempt in range(1, max_retries + 1):
            t0 = time.time()
            try:
                path = hf_hub_download(
                    repo_id=REPO_ID,
                    filename=shard,
                    resume_download=True
                )
                dt = time.time() - t0
                file_size = Path(path).stat().st_size / (1024**3)
                print(f"[{idx}/{len(SHARDS)}] COMPLETED {shard} ({file_size:.2f} GB) in {dt:.1f}s", flush=True)
                success = True
                break
            except Exception as e:
                print(f"[{idx}/{len(SHARDS)}] Attempt {attempt}/{max_retries} failed with error: {e}", flush=True)
                time.sleep(3)
                
        if not success:
            print(f"FATAL: Failed to download shard {shard} after {max_retries} attempts.", flush=True)
            sys.exit(1)
            
    total_time = time.time() - total_start
    print(f"\n=== ALL SHARDS DOWNLOADED SUCCESSFULLY in {total_time:.1f}s ===", flush=True)

if __name__ == "__main__":
    main()
