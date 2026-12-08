# Dataset Preparation Guide

## Recommended Public Datasets
1. **PlantVillage** (lab-captured leaf photographs across Tomato, Potato, Bell Pepper/Chilli, etc.)
2. **PlantDoc** (real-world field images with natural backgrounds, shadows, and mixed lighting)
3. **Rice Leaf Diseases Dataset / Cotton Leaf Disease Dataset** (for Paddy and Cotton classes relevant to Uttar Pradesh)

## Preventing Data Leakage
Run `prepare_plantvillage.py` before training:
```bash
python ml/dataset/prepare_plantvillage.py --raw-dir path/to/raw_classes --output-dir ml/dataset/processed
```

This script:
1. Deduplicates identical files using MD5 hashes across splits.
2. Groups augmented variants sharing a base filename stem so augmented copies never leak across `train`, `val`, and `test`.
3. Keeps `test/` completely isolated for final post-training evaluation.
