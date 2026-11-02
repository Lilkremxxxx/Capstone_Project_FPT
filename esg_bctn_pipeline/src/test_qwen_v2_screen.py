"""
Quick test of Qwen2.5-VL loading and low-res screening.
"""
import sys
import time
from pathlib import Path
from PIL import Image
import pymupdf
import torch

sys.path.insert(0, str(Path(__file__).resolve().parent))
from qwen_engine import QwenVLEngine

def test():
    print("Testing Qwen2.5-VL engine initialization...")
    t0 = time.time()
    engine = QwenVLEngine.get_instance()
    engine.load_model()
    print(f"Model loaded in {time.time() - t0:.2f}s")

    # Render a test page from data/ACB/2021/raw.pdf
    pdf_path = Path("data/ACB/2021/raw.pdf")
    if pdf_path.exists():
        doc = pymupdf.open(pdf_path)
        pix = doc[0].get_pixmap(dpi=72)
        img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
        img.thumbnail((512, 512))
        
        prompt = "Analyze this corporate annual report page image. Is it relevant to ESG, governance, HR, or financial disclosures? Reply in JSON with keys: relevant, section_type."
        messages = [{"role": "user", "content": [{"type": "image", "image": img}, {"type": "text", "text": prompt}]}]
        text_prompt = engine.processor.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        inputs = engine.processor(text=[text_prompt], images=[img], padding=True, return_tensors="pt").to("cuda:0")

        t1 = time.time()
        with torch.no_grad():
            gen_ids = engine.model.generate(**inputs, max_new_tokens=64, do_sample=False)
        out = engine.processor.batch_decode(gen_ids[:, inputs.input_ids.shape[1]:], skip_special_tokens=True)[0]
        print(f"Inference completed in {time.time() - t1:.2f}s:")
        print("Output:", out)
        print("Qwen2.5-VL engine test PASSED!")

if __name__ == "__main__":
    test()
