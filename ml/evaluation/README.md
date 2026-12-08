# Model Evaluation & Known Limitations

## Evaluation Protocol
1. Run `evaluate.py` separately on the held-out PlantVillage `test/` split and on an independent **real-world field photo** test set (e.g., PlantDoc or UP field samples):
   ```bash
   python ml/evaluation/evaluate.py --weights ml/models/kisanmitra_mobilenetv2.pt --test-dir ml/dataset/processed/test
   python ml/evaluation/evaluate.py --weights ml/models/kisanmitra_mobilenetv2.pt --test-dir path/to/field_photos --output-dir ml/evaluation/field_results
   ```
2. Metrics reported:
   - Overall Accuracy
   - Per-class and Macro Precision, Recall, F1-score
   - Confusion Matrix (`confusion_matrix.png` and `evaluation_report.json`)

## Scientific Limitations (Always Disclose to Farmers & Judges)
- **Domain Shift (Lab vs. Field)**: Models trained solely on PlantVillage (single detached leaf on uniform grey/black background) suffer substantial accuracy drops when evaluated on cluttered outdoor field photos with soil, shadows, overlapping leaves, or dew.
- **Symptom Overlap**: Nutrient deficiencies (Nitrogen/Potassium/Magnesium chlorosis) and abiotic stress (sunscald, herbicide drift, waterlogging) often resemble fungal or viral leaf lesions.
- **No Unverified 99% Claims**: KisanMitra AI never reports unverified accuracy claims. When no trained checkpoint is loaded, the platform explicitly activates **Development / Demo Mode** and warns farmers to consult their district Krishi Vigyan Kendra (KVK).
