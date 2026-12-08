import base64
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
import numpy as np

from app.ai.disease_knowledge import DISEASE_KNOWLEDGE
from app.ai.opencv_analyzer import analyze_leaf_image_opencv
from app.config import get_settings


class DiseaseDetectorService:
    """
    Universal Any-Crop Disease & Symptom Detection Service:
    1. Trained PyTorch MobileNetV2 checkpoint (if MODEL_WEIGHTS_PATH exists): runs neural classification across all trained classes.
    2. Gemini Vision Multimodal (if GEMINI_API_KEY is configured): inspects the exact uploaded crop/leaf/grain image directly to identify crop species + specific disease (e.g., Wheat Loose Smut / Kanki, Tomato Early Blight, Rice Blast, etc.).
    3. Honest OpenCV Visual Symptom Fallback (when neither trained weights nor GEMINI_API_KEY is available): analyzes the actual pixel/lesion signature without forcing or faking a wrong crop name.
    """

    def __init__(self) -> None:
        self.settings = get_settings()
        self.device = None
        self.torch = None
        self.model: Any = None
        self.preprocess: Any = None
        self.class_names: List[str] = []
        self.trained_model_loaded: bool = False
        self.model_metadata: Dict[str, Any] = {}
        self._try_load_trained_weights()

    def _try_load_trained_weights(self) -> None:
        weights_path = Path(self.settings.model_weights_path)
        if not weights_path.exists():
            self.trained_model_loaded = False
            return

        try:
            import torch
            import torch.nn as nn
            from torchvision import models, transforms

            device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
            checkpoint = torch.load(weights_path, map_location=device, weights_only=True)
            class_names = checkpoint.get("class_names")
            if not class_names or not isinstance(class_names, list):
                return

            model = models.mobilenet_v2(weights=None)
            in_features = model.classifier[1].in_features
            model.classifier[1] = nn.Linear(in_features, len(class_names))
            model.load_state_dict(checkpoint["model_state_dict"])
            model.to(device)
            model.eval()

            self.torch = torch
            self.device = device
            self.model = model
            self.preprocess = transforms.Compose([
                transforms.ToPILImage(),
                transforms.Resize((224, 224)),
                transforms.ToTensor(),
                transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
            ])
            self.class_names = class_names
            self.trained_model_loaded = True
            self.model_metadata = {
                "dataset": checkpoint.get("dataset", "PlantVillage"),
                "val_accuracy": checkpoint.get("val_accuracy"),
                "architecture": "MobileNetV2 (PyTorch)",
            }
        except (ImportError, OSError, Exception) as exc:
            self.model = None
            self.trained_model_loaded = False
            self.model_metadata = {"load_error": str(exc)}

    def _predict_with_pytorch(self, rgb_image: np.ndarray, crop_hint: Optional[str] = None) -> Tuple[str, float]:
        assert self.model is not None and self.torch is not None and self.preprocess is not None
        tensor = self.preprocess(rgb_image).unsqueeze(0).to(self.device)
        with self.torch.no_grad():
            logits = self.model(tensor)
            probs = self.torch.softmax(logits, dim=1)[0].cpu().numpy()

        if crop_hint and crop_hint.lower() not in ("auto", ""):
            crop_prefix = f"{crop_hint.strip().title()}___"
            candidate_indices = [
                idx for idx, name in enumerate(self.class_names) if name.startswith(crop_prefix)
            ]
            if candidate_indices:
                sub_probs = probs[candidate_indices]
                best_local = int(np.argmax(sub_probs))
                best_idx = candidate_indices[best_local]
                denom = float(np.sum(sub_probs)) or 1.0
                return self.class_names[best_idx], round(float(sub_probs[best_local] / denom), 4)

        best_idx = int(np.argmax(probs))
        return self.class_names[best_idx], round(float(probs[best_idx]), 4)

    def _analyze_with_gemini_vision(
        self,
        image_bytes: bytes,
        mime_type: str,
        notes: str = "",
        metrics: Optional[Dict[str, Any]] = None,
    ) -> Optional[Dict[str, Any]]:
        api_key = self.settings.gemini_api_key
        if not api_key:
            return None

        prompt = (
            "You are an expert Indian agricultural plant pathologist advising farmers in Uttar Pradesh, India. "
            "Inspect ONLY the uploaded image carefully. Identify what exact crop/plant is shown (for example: Wheat / Gehun, Loose Smut / Kanki, Maize, Rice/Paddy, Mustard, Potato, Tomato, Chilli, Cotton, Sugarcane, Mango, etc.) and diagnose the exact disease, pest damage, smut/kanki infection, or nutrient deficiency visible in this image. "
            "If the image is NOT a plant/crop or is too blurry to tell, set confidence below 35 and state that clearly. "
            f"Farmer note (optional context): '{notes or 'None'}'. "
            "Return STRICTLY valid JSON (no markdown fences) with keys:\n"
            "{\n"
            '  "identified_crop": "string (e.g. Wheat, Tomato, Maize, or Unclear Image)",\n'
            '  "predicted_disease": "string (exact disease/pest/condition name, including local UP term if relevant e.g. Loose Smut / Kanki)",\n'
            '  "confidence": number (0 to 95),\n'
            '  "severity": "Low" | "Moderate" | "High",\n'
            '  "visible_symptoms": ["3-4 concise visual observations directly seen in this image"],\n'
            '  "prevention_methods": ["3 practical prevention steps for UP farmers"],\n'
            '  "treatment_recommendations": ["3 safe, actionable treatment steps + advise KVK verification before chemical sprays"]\n'
            "}"
        )

        image_b64 = base64.b64encode(image_bytes).decode("utf-8")
        try:
            from google import genai  # type: ignore

            client = genai.Client(api_key=api_key)
            interaction = client.interactions.create(
                model=self.settings.gemini_model,
                input=[
                    {"type": "text", "text": prompt},
                    {"type": "image", "data": image_b64, "mime_type": mime_type or "image/jpeg"},
                ],
            )
            raw_text = (getattr(interaction, "output_text", None) or "").strip()
        except Exception:
            try:
                import httpx

                url = "https://generativelanguage.googleapis.com/v1beta/interactions"
                resp = httpx.post(
                    url,
                    headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
                    json={
                        "model": self.settings.gemini_model,
                        "input": [
                            {"type": "text", "text": prompt},
                            {"type": "image", "data": image_b64, "mime_type": mime_type or "image/jpeg"},
                        ],
                    },
                    timeout=25.0,
                )
                resp.raise_for_status()
                data = resp.json()
                outputs = data.get("outputs") or []
                raw_text = "\n".join(o.get("text", "") for o in outputs if o.get("type") == "text").strip()
            except Exception:
                return None

        if not raw_text:
            return None

        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text, flags=re.IGNORECASE | re.DOTALL).strip()
        try:
            parsed = json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
            if not match:
                return None
            try:
                parsed = json.loads(match.group(0))
            except Exception:
                return None

        conf = float(parsed.get("confidence", 65.0))
        conf = max(5.0, min(98.0, conf))
        severity = parsed.get("severity", "Moderate")
        if severity not in ("Low", "Moderate", "High"):
            severity = "Moderate"

        crop_label = str(parsed.get("identified_crop") or "Detected Crop").strip()
        low_conf = conf < 70.0

        return {
            "identified_crop": crop_label,
            "predicted_disease": str(parsed.get("predicted_disease") or "Crop Stress / Condition"),
            "confidence": round(conf, 1),
            "severity": severity,
            "is_demo_mode": False,
            "model_used": f"Gemini Multimodal Vision ({self.settings.gemini_model})",
            "low_confidence_warning": low_conf,
            "uncertainty_message": (
                "Low Confidence Warning: Image lighting, angle, or focus reduced visual certainty. "
                "Upload a closer daylight photograph or verify with your district KVK specialist."
                if low_conf
                else None
            ),
            "visible_symptoms": list(parsed.get("visible_symptoms") or []),
            "leaf_metrics": metrics or {},
            "prevention_methods": list(parsed.get("prevention_methods") or []),
            "treatment_recommendations": list(parsed.get("treatment_recommendations") or []),
            "expert_consult_recommended": low_conf or severity == "High",
        }

    def _predict_universal_opencv_demo(
        self,
        metrics: Dict[str, Any],
        notes: str = "",
    ) -> Dict[str, Any]:
        """
        Crop-agnostic OpenCV symptom analyzer used ONLY when neither trained PlantVillage
        weights nor GEMINI_API_KEY is available. Never mislabels unknown images as Tomato.
        """
        green = metrics["green_healthy_pct"]
        yellow = metrics["yellow_chlorosis_pct"]
        rust = metrics.get("rust_brown_pct", 0.0)
        dark_smut = metrics.get("dark_smut_pct", 0.0)
        white = metrics.get("white_patch_pct", 0.0)
        spots = metrics["detected_spot_clusters"]
        low_vis = metrics["low_foliage_visibility"]

        observed = [
            (
                f"OpenCV image measurements: {green:.1f}% green tissue, {yellow:.1f}% yellow chlorosis, "
                f"{rust:.1f}% rust/brown lesions, {dark_smut:.1f}% dark/sooty spore or necrotic area, "
                f"and {white:.1f}% white/powdery patches ({spots} spot clusters)."
            )
        ]

        notes_lower = (notes or "").lower()
        crop_label = "Auto-Detected (Visual Symptom Mode)"
        if any(k in notes_lower for k in ["kanki", "smut", "wheat", "gehun", "गेहूं", "कनकी"]):
            crop_label = "Wheat / Grain Ear (From Note + Image)"

        if low_vis and dark_smut < 10.0:
            disease = "Unclear / Low Plant Visibility in Photo"
            severity = "Moderate"
            conf = 38.0
            symptoms = observed + [
                "Very little green, yellow, or dark plant symptom texture detected cleanly in frame.",
                "Upload a closer, well-lit close-up of the affected leaf, stem, or grain head.",
            ]
            prevention = [
                "Capture the affected plant part against a plain background in bright natural daylight.",
            ]
            treatment = [
                "Re-upload a sharper close-up photo, or configure GEMINI_API_KEY for full vision diagnosis across any crop.",
            ]
        elif dark_smut >= 14.0 and (dark_smut > rust or "kanki" in notes_lower or "smut" in notes_lower):
            disease = "Black / Sooty Spore Mass (Possible Loose Smut / Kanki or Severe Necrotic Rot)"
            severity = "High"
            conf = 64.0
            symptoms = observed + [
                "Prominent black/dark-brown powdery or necrotic region observed in the uploaded crop photograph.",
                "In Wheat/Barley ear heads in Uttar Pradesh, black powdery spore replacement of grains indicates Loose Smut (Kanki / Kandua); on leaves/pods it can indicate severe blight or fungal rot.",
            ]
            prevention = [
                "Use certified smut-free seed and treat seeds before next sowing (e.g., Carboxin / Tebuconazole or Trichoderma bio-agent as advised by UP KVK).",
                "Do NOT save grain from smut/kanki-infected fields as next season's seed.",
                "Ensure clean field drainage to prevent secondary fungal rots.",
            ]
            treatment = [
                "For Loose Smut (Kanki) on wheat/barley ears: carefully cover infected black ears with a paper/polythene bag, cut and bury/burn them away from the field so black spores do not blow onto healthy flowers.",
                "Spraying fungicides on already-emerged smutted wheat heads cannot cure that ear; focus on rogueing infected heads early and seed treatment next season.",
                "Confirm exact crop & pathogen with your district KVK specialist or Kisan Call Centre (1800-180-1551).",
            ]
        elif rust >= 8.0 or spots >= 6:
            disease = "Rust / Fungal Leaf Spot & Blight Symptom Pattern"
            severity = "Moderate"
            conf = 62.0
            symptoms = observed + [
                "Distinct orange-brown, reddish-brown, or dark necrotic spot clusters detected across plant tissue.",
                "Consistent with fungal rust pustules, early/late blight, or leaf spot lesions.",
            ]
            prevention = [
                "Remove badly spotted lower leaves and avoid overhead evening irrigation.",
                "Maintain proper row spacing and balanced Potash nutrition.",
            ]
            treatment = [
                "Avoid random chemical mixing; show the photo to your nearest UP KVK or agri-clinic for crop-specific fungicide selection.",
                "Monitor neighboring rows over the next 48 hours, especially in high humidity or fog.",
            ]
        elif white >= 15.0:
            disease = "White Powdery / Downy Mildew Coating Pattern"
            severity = "Moderate"
            conf = 58.0
            symptoms = observed + [
                "Noticeable pale-white dusty or cottony patches detected on plant surface.",
            ]
            prevention = [
                "Avoid dense canopy shading and excess nitrogen top-dressing.",
            ]
            treatment = [
                "Consult KVK on wettable sulphur or crop-appropriate mildew management.",
            ]
        elif yellow >= 14.0:
            disease = "Yellowing / Chlorosis or Viral Mosaic Pattern"
            severity = "Moderate"
            conf = 60.0
            symptoms = observed + [
                "Significant yellow discoloration (chlorosis) detected compared to healthy green chlorophyll.",
                "Can be caused by Nitrogen/Iron/Zinc deficiency, waterlogging, or sucking pests (whitefly/aphid virus).",
            ]
            prevention = [
                "Check field drainage and install yellow sticky traps to monitor sucking pests.",
                "Verify soil nutrient status with a Soil Health Card test.",
            ]
            treatment = [
                "Inspect leaf undersides for whiteflies/aphids; use Neem oil (Azadirachtin 1500 ppm) if pests are seen.",
                "If yellowing is uniform without pests, verify Nitrogen/Zinc deficiency before top-dressing.",
            ]
        else:
            disease = "Predominantly Healthy Green Foliage"
            severity = "Low"
            conf = 68.0
            symptoms = observed + [
                "Majority of visible tissue is healthy green with minimal necrotic spotting or chlorosis.",
            ]
            prevention = [
                "Continue regular morning irrigation and weekly field scouting.",
            ]
            treatment = [
                "No chemical treatment needed based on this image.",
            ]

        return {
            "identified_crop": crop_label,
            "predicted_disease": disease,
            "confidence": conf,
            "severity": severity,
            "is_demo_mode": True,
            "model_used": "Development Demo Mode (OpenCV Universal Symptom Analyzer — Configure GEMINI_API_KEY or PlantVillage .pt for exact species ID)",
            "low_confidence_warning": True,
            "uncertainty_message": (
                "Development / Demo Mode Active: OpenCV analyzed the visual color, spot, and spore patterns in your uploaded photo, "
                "but exact crop species & pathogen classification requires either a trained multi-crop `.pt` model or `GEMINI_API_KEY` in `backend/.env`. "
                "Please verify with your district KVK expert before applying chemical treatments."
            ),
            "visible_symptoms": symptoms,
            "leaf_metrics": metrics,
            "prevention_methods": prevention,
            "treatment_recommendations": treatment,
            "expert_consult_recommended": True,
        }

    def analyze(
        self,
        image_bytes: bytes,
        crop_type: str = "Auto",
        mime_type: str = "image/jpeg",
        notes: str = "",
    ) -> Dict[str, Any]:
        rgb_image, metrics = analyze_leaf_image_opencv(image_bytes)

        # 1. If a trained PyTorch MobileNetV2 model exists, run neural inference
        if self.trained_model_loaded and self.model is not None:
            class_key, confidence = self._predict_with_pytorch(rgb_image, crop_hint=crop_type)
            info = DISEASE_KNOWLEDGE.get(class_key)
            if info:
                conf_pct = round(confidence * 100.0, 1)
                low_conf = conf_pct < 70.0 or metrics["low_foliage_visibility"]
                return {
                    "identified_crop": info["crop"],
                    "predicted_disease": info["disease_name"],
                    "confidence": conf_pct,
                    "severity": info["severity"],
                    "is_demo_mode": False,
                    "model_used": self.model_metadata.get("architecture", "MobileNetV2 (PyTorch Trained)"),
                    "low_confidence_warning": low_conf,
                    "uncertainty_message": (
                        "Low Confidence Warning: Lighting or focus reduced certainty. Re-capture in daylight or consult KVK."
                        if low_conf
                        else None
                    ),
                    "visible_symptoms": [
                        f"OpenCV metrics: {metrics['green_healthy_pct']}% green, {metrics['yellow_chlorosis_pct']}% yellow, {metrics['necrotic_spot_pct']}% necrotic spots."
                    ]
                    + info["symptoms"],
                    "leaf_metrics": metrics,
                    "prevention_methods": info["prevention"],
                    "treatment_recommendations": info["treatment"],
                    "expert_consult_recommended": low_conf or info["severity"] == "High",
                }

        # 2. If GEMINI_API_KEY is configured, use Gemini Multimodal Vision on the exact image
        gemini_result = self._analyze_with_gemini_vision(
            image_bytes=image_bytes,
            mime_type=mime_type,
            notes=notes,
            metrics=metrics,
        )
        if gemini_result is not None:
            return gemini_result

        # 3. Transparent OpenCV universal symptom fallback (never forces a wrong crop like Tomato)
        return self._predict_universal_opencv_demo(metrics=metrics, notes=notes)


_detector_instance: DiseaseDetectorService | None = None


def get_disease_detector() -> DiseaseDetectorService:
    global _detector_instance
    if _detector_instance is None:
        _detector_instance = DiseaseDetectorService()
    return _detector_instance
