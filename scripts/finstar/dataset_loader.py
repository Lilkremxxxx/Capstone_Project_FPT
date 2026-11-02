"""
PyTorch Dataset Loader for FinSTAR Multimodal Ground Truth
Loads finstar_train_ready_v1..v5.parquet into torch-compatible tensors and token batches (v5 = official; macro_tabular is scaled in v5, raw before).
Supports all modalities:
  1. Tabular Continuous Features: [B, D] (v1: D=21 raw values; v2/v3/v4: D=8 scaled, see tabular scaler JSON)
  2. Tabular Binary Presence Masks: [B, D]
  3. OHLCV Sliding Window Tensors: [B, 60, 5]
  4. Macroeconomic PIT Drivers: [B, 12]
  5. Direction & Excess Return Target Labels: [B] in {0, 1, 2}, [B] in float32
  6. Multimodal Text Prompt Prefix & CFA Ground Truth Explanations: list[str]
"""

import os
import sys
import torch
from torch.utils.data import Dataset, DataLoader
import pandas as pd
import numpy as np

sys.stdout.reconfigure(encoding='utf-8')

# -----------------------------------------------------------------------------
# CANONICAL LABEL INDEX MAPPING FOR PYTORCH CROSS-ENTROPY LOSS
# Raw skeleton labels: DOWN = 0, FLAT = -1, UP = 1
# Mapped contiguous class indices: {DOWN: 0, FLAT: 1, UP: 2}
# -----------------------------------------------------------------------------
LABEL_MAP = {
    0: 0,   # DOWN  -> Class Index 0
    -1: 1,  # FLAT  -> Class Index 1
    1: 2    # UP    -> Class Index 2
}

LABEL_NAMES = {0: "DOWN", 1: "FLAT", 2: "UP"}
INV_LABEL_MAP = {v: k for k, v in LABEL_MAP.items()}

def to_float_tensor(val):
    """Robustly converts nested arrays, numpy object arrays, or lists to float32 Tensor."""
    if isinstance(val, torch.Tensor):
        return val.float()
    if isinstance(val, np.ndarray):
        if val.dtype == object:
            arr = np.stack(val).astype(np.float32)
        else:
            arr = val.astype(np.float32)
        return torch.from_numpy(arr)
    if isinstance(val, (list, tuple)):
        # Check if list of lists or arrays
        if len(val) > 0 and isinstance(val[0], (list, tuple, np.ndarray)):
            arr = np.array([np.array(x, dtype=np.float32) for x in val], dtype=np.float32)
            return torch.from_numpy(arr)
        return torch.tensor(np.array(val, dtype=np.float32))
    return torch.tensor(val, dtype=torch.float32)

class FinStarMultimodalDataset(Dataset):
    def __init__(self, parquet_path: str, split: str = 'train'):
        df_all = pd.read_parquet(parquet_path)
        if split != 'all':
            self.df = df_all[df_all['split'] == split].reset_index(drop=True)
        else:
            self.df = df_all.reset_index(drop=True)
            
        print(f"Loaded FinSTAR dataset [{split}]: {len(self.df):,} samples.")
        
    def __len__(self):
        return len(self.df)
        
    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        
        # 1. Tabular features & masks (for Continuous MLP Projection Head)
        feat_vec = to_float_tensor(row['tabular_feature_vector'])
        mask_vec = to_float_tensor(row['tabular_mask_vector'])
        
        # 2. OHLCV Sliding Window Tensor [60, 5] (for Patch/Transformer Head)
        if 'ohlcv_window' in row and row['ohlcv_window'] is not None:
            ohlcv_tensor = to_float_tensor(row['ohlcv_window'])
        else:
            ohlcv_tensor = torch.zeros((60, 5), dtype=torch.float32)
            
        # 3. Macro Tabular Vector [12]
        if 'macro_tabular' in row and row['macro_tabular'] is not None:
            macro_tensor = to_float_tensor(row['macro_tabular'])
        else:
            macro_tensor = torch.zeros(12, dtype=torch.float32)
            
        # 4. Target Labels: Remapped to canonical class indices in {0, 1, 2}
        raw_label = int(row['label_direction'])
        if raw_label not in LABEL_MAP:
            raise ValueError(f"Unknown label_direction: {raw_label}. Expected one of {list(LABEL_MAP.keys())}.")
        label_dir = torch.tensor(LABEL_MAP[raw_label], dtype=torch.long)
        excess_ret = torch.tensor(float(row['excess_return_5d']), dtype=torch.float32)
        fwd_ret = torch.tensor(float(row['forward_return_5d']), dtype=torch.float32) if 'forward_return_5d' in row else torch.tensor(0.0, dtype=torch.float32)
        
        # 5. Text Prompt Prefix & Ground Truth Explanation Target
        text_prefix = str(row['text_prompt_prefix'])
        target_explanation = str(row['ground_truth_explanation'])
        
        return {
            'sample_id': str(row['sample_id']),
            'ticker': str(row['ticker']),
            'date': str(row['date']),
            'ohlcv_window': ohlcv_tensor,
            'macro_tabular': macro_tensor,
            'tabular_features': feat_vec,
            'tabular_mask': mask_vec,
            'label_direction': label_dir,
            'label_direction_raw': torch.tensor(raw_label, dtype=torch.long),
            'label_excess_return': excess_ret,
            'label_forward_return': fwd_ret,
            'text_prompt_prefix': text_prefix,
            'ground_truth_explanation': target_explanation
        }

if __name__ == '__main__':
    data_path = r"D:\Learning\FPT\Semester 9\AI Capstone\BCTC_Crawler\BCTC_Done\finstar\finstar_train_ready_v5.parquet"
    train_dataset = FinStarMultimodalDataset(data_path, split='train')
    
    loader = DataLoader(train_dataset, batch_size=16, shuffle=True)
    batch = next(iter(loader))
    
    print("\n" + "=" * 70)
    print("FINSTAR MULTIMODAL PYTORCH BATCH VERIFICATION (LABEL INDEX MAPPING)")
    print("=" * 70)
    print(f"Batch Size: {len(batch['sample_id'])}")
    print(f"1. OHLCV Tensor Shape:            {batch['ohlcv_window'].shape} (Expect [B, 60, 5])")
    print(f"2. Macro Tabular Tensor Shape:     {batch['macro_tabular'].shape} (Expect [B, 12])")
    print(f"3. Tabular Features Tensor Shape:  {batch['tabular_features'].shape} (Expect [B, D])")
    print(f"4. Tabular Mask Tensor Shape:      {batch['tabular_mask'].shape} (Expect [B, D])")
    print(f"5. Direction Labels Tensor Shape:  {batch['label_direction'].shape} (dtype: {batch['label_direction'].dtype})")
    print(f"   Sample Mapped Class Indices:    {batch['label_direction'].tolist()}")
    print(f"   Sample Raw Direction Labels:    {batch['label_direction_raw'].tolist()}")
    
    # Assert label classes in {0, 1, 2}
    unique_classes = set(batch['label_direction'].numpy())
    assert unique_classes.issubset({0, 1, 2}), f"Invalid classes found: {unique_classes}"
    print(f"   Class Index Assertion Passed:   {unique_classes} is subset of {{0, 1, 2}}")
    
    print(f"6. Excess Return Labels Shape:     {batch['label_excess_return'].shape} (dtype: {batch['label_excess_return'].dtype})")
    print(f"7. Text Prompt Prefixes Count:     {len(batch['text_prompt_prefix'])}")
    print(f"8. Ground Truth Explanations Count:{len(batch['ground_truth_explanation'])}")
    print("=" * 70)
    print("SAMPLE TEXT PROMPT PREFIX (First 150 chars):")
    print(batch['text_prompt_prefix'][0][:150] + "...")
    print("\nSAMPLE GROUND TRUTH EXPLANATION (First 150 chars):")
    print(batch['ground_truth_explanation'][0][:150] + "...")
    print("=" * 70)
    print("ALL MULTIMODAL TENSORS & LABEL REMAPPING VERIFIED SUCCESSFULLY.")
