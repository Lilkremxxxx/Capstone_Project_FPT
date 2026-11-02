"""
Test sanity audit on 5 pages using Qwen2.5-VL.
"""
import sys
import json
import re
from pathlib import Path
from PIL import Image
import pymupdf
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qwen_engine import QwenVLEngine

PROMPT = """Analyze this Vietnamese corporate annual report page image.
Respond ONLY in JSON format:
{
  "heading": "main title or header text",
  "domain": "Governance" | "Human Capital" | "Environment" | "Risk" | "Strategy" | "Divider/Cover",
  "detected_features": ["feature_names"],
  "evidence": "brief verbatim quote or description",
  "has_explicit_metrics": true | false,
  "metric_details": "exact number or 'Qualitative only'"
}"""

def main():
    qwen = QwenVLEngine.get_instance()
    qwen.load_model()
    
    test_pages = [
        ("CII", 2023, 2),
        ("CII", 2023, 10),
        ("DCM", 2024, 87),
        ("FRT", 2023, 26),
        ("PVD", 2024, 24)
    ]
    
    for ticker, year, pnum in test_pages:
        pdf_path = Path("data") / ticker / str(year) / "raw.pdf"
        doc = pymupdf.open(pdf_path)
        pix = doc[pnum - 1].get_pixmap(dpi=100)
        doc.close()
        
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        img.thumbnail((768, 768))
        
        messages = [{"role": "user", "content": [{"type": "image", "image": img}, {"type": "text", "text": PROMPT}]}]
        text_prompt = qwen.processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = qwen.processor(text=[text_prompt], images=[img], padding=True, return_tensors="pt").to("cuda:0")
        
        with torch.no_grad():
            gen_ids = qwen.model.generate(**inputs, max_new_tokens=160, do_sample=False)
        out = qwen.processor.batch_decode(gen_ids[:, inputs.input_ids.shape[1]:], skip_special_tokens=True)[0]
        
        print(f"\n=== {ticker}-{year} Page {pnum} ===")
        m = re.search(r'\{.*\}', out, re.DOTALL)
        if m:
            print(m.group(0))
        else:
            print(out)

if __name__ == "__main__":
    main()
