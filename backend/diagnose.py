"""Diagnose model bias across test images."""
import sys, torch
sys.path.insert(0, '.')
from PIL import Image
from ml.inference import local_analyzer, CNN_CLASS_NAMES, MODEL_TEMPERATURE
import os

test_dir = r'c:\Users\farha\OneDrive\Desktop\Kv\dermsight-ai-tool\image_to_test'

for fname in sorted(os.listdir(test_dir)):
    fpath = os.path.join(test_dir, fname)
    try:
        img = Image.open(fpath).convert('RGB')
        tensor = local_analyzer.transform(img).unsqueeze(0).to(local_analyzer.device)
        with torch.no_grad():
            out = local_analyzer.model(tensor)
            probs = torch.nn.functional.softmax(out / MODEL_TEMPERATURE, dim=1)[0]

        top_idx = probs.argmax().item()
        top_conf = probs[top_idx].item() * 100
        top_name = CNN_CLASS_NAMES[top_idx]
        
        rel = local_analyzer._is_relevant_image(img, probs)
        
        print(f"\n{'='*60}")
        print(f"FILE: {fname}")
        print(f"  Top prediction: {top_name} ({top_conf:.1f}%)")
        print(f"  All probs: ", end="")
        for i, name in enumerate(CNN_CLASS_NAMES):
            short = name[:12]
            print(f"{short}={probs[i].item()*100:.1f}% ", end="")
        print()
        print(f"  Is relevant: {rel['is_relevant']}  (score: {rel.get('relevance_score', '?')}/100)")
        print(f"  Max conf: {rel['max_confidence']}, Entropy: {rel['entropy']}, Skin ratio: {rel['skin_ratio']}, Texture: {rel['texture_variance']}, Top2-gap: {rel.get('top2_gap', '?')}")
        if not rel['is_relevant']:
            print(f"  REJECTED: {rel['rejection_reason'][:80]}")
    except Exception as e:
        print(f"\n{fname}: ERROR - {e}")
