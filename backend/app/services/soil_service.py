from typing import Any, Dict, List

from app.models.schemas import SoilAdvisoryRequest


ROTATION_MAP: Dict[str, List[str]] = {
    "Tomato": [
        "Tomato -> Okra / Bottle Gourd -> Cowpea / Moong (fixes atmospheric nitrogen and breaks bacterial wilt cycle).",
        "Avoid planting Potato, Chilli, or Brinjal (Solanaceae family) immediately after Tomato on the same plot.",
    ],
    "Potato": [
        "Potato -> Spring Maize or Summer Moong -> Paddy / Kharif Pulse (maximizes residual fertilizer recovery).",
        "Avoid back-to-back Potato/Tomato cropping to suppress soil-borne Late Blight & scurf inoculum.",
    ],
    "Rice": [
        "Rice (Kharif) -> Wheat or Mustard (Rabi) -> Summer Moong/Urad (Zaid) for Gangetic plain fertility recovery.",
        "Incorporate Dhaincha (Sesbania) green manure before transplanting Rice to boost organic carbon.",
    ],
    "Cotton": [
        "Cotton -> Chickpea (Chana) or Mustard -> Sorghum/Cluster Bean to rebuild organic matter.",
        "Intercrop Cotton with Green Gram (Moong) in early growth stages for extra income and weed suppression.",
    ],
    "Chilli": [
        "Chilli -> Maize or Groundnut -> Onion / Garlic (reduces anthracnose and root-knot nematode buildup).",
        "Avoid planting Tomato or Potato immediately before or after Chilli.",
    ],
}

SOIL_CONSERVATION_BASE: List[str] = [
    "Add 4-5 tonnes/acre of well-decomposed Farmyard Manure (FYM) or vermicompost before land preparation.",
    "Avoid burning crop residue (parali); use bio-decomposer or incorporate stubble into soil to preserve organic carbon.",
    "Use laser land leveling and ridge-furrow / drip irrigation where feasible to prevent nutrient leaching and erosion.",
]


def evaluate_soil_health(req: SoilAdvisoryRequest) -> Dict[str, Any]:
    deficiencies: List[str] = []
    fertilizer_guidance: List[str] = []
    soil_notes: List[str] = []
    score = 72
    needs_lab_test = not req.lab_tested

    soil_lower = req.soil_type.lower()
    if "usar" in soil_lower or "alkaline" in soil_lower or "sodic" in soil_lower:
        soil_notes.append(
            "Usar / sodic-alkaline patches are common in parts of central & eastern UP; gypsum application and green manuring with Dhaincha help reclaim soil structure."
        )
        score -= 10
    elif "alluvial" in soil_lower or "doab" in soil_lower or "loam" in soil_lower:
        soil_notes.append(
            "Alluvial / Doab loam soils of Uttar Pradesh are naturally fertile with good drainage, though continuous Rice-Wheat cropping often depletes nitrogen, zinc, and organic carbon."
        )
        score += 6
    elif "black" in soil_lower or "mar" in soil_lower:
        soil_notes.append(
            "Black (Mar/Kabar) soil common in Bundelkhand retains moisture well but cracks when dry; avoid waterlogging and sow on ridges."
        )
    elif "sandy" in soil_lower:
        soil_notes.append(
            "Sandy loam drains fast and leaches nitrogen quickly; apply fertilizers in 3 smaller split doses along with compost."
        )

    # pH assessment (only if farmer provided an actual value)
    if req.ph is not None:
        if req.ph < 6.0:
            deficiencies.append(f"Acidic Soil (pH {req.ph:.1f}): Phosphorus and Calcium availability drops; micronutrients may become toxic.")
            fertilizer_guidance.append("Apply agricultural lime (Chuna) as per KVK soil test dosage before sowing to raise pH toward 6.5.")
            score -= 12
        elif req.ph > 8.2:
            deficiencies.append(f"Alkaline / Sodic Soil (pH {req.ph:.1f}): Iron, Zinc, and Phosphorus lock up in soil.")
            fertilizer_guidance.append("Apply agricultural Gypsum (Calcium Sulphate) + organic compost/FYM and Zinc Sulphate (ZnSO4) based on Soil Health Card.")
            score -= 14
        else:
            soil_notes.append(f"Measured pH ({req.ph:.1f}) is in a favorable range (6.0–8.0) for nutrient uptake by {req.crop_type}.")
            score += 6
    else:
        needs_lab_test = True
        deficiencies.append("Soil pH not provided: Do not guess pH. Collect a composite soil sample (15 cm depth from 6–8 spots) for lab testing.")

    # NPK levels assessment
    unknown_npk = []
    if req.nitrogen_level == "Low":
        deficiencies.append("Low Nitrogen (N): Causes pale yellow older leaves, weak tillering/branching, and stunted growth.")
        fertilizer_guidance.append("Split Nitrogen application (1/3 basal + 1/3 at vegetative stage + 1/3 at flowering/panicle stage) using Neem-coated Urea + Vermicompost.")
        score -= 10
    elif req.nitrogen_level == "High":
        deficiencies.append("High Nitrogen (N): Excess nitrogen leads to soft leafy growth and invites fungal diseases & sucking pests.")
        fertilizer_guidance.append("Reduce Urea dosage by 25–30% and skip unnecessary top-dressing.")
    elif req.nitrogen_level == "Unknown":
        unknown_npk.append("Nitrogen (N)")

    if req.phosphorus_level == "Low":
        deficiencies.append("Low Phosphorus (P): Causes poor root development, delayed flowering, and purplish-green leaf margins.")
        fertilizer_guidance.append("Apply basal DAP or Single Super Phosphate (SSP) near the root zone at sowing/transplanting, enriched with PSB biofertilizer.")
        score -= 8
    elif req.phosphorus_level == "Unknown":
        unknown_npk.append("Phosphorus (P)")

    if req.potassium_level == "Low":
        deficiencies.append("Low Potassium (K): Causes leaf edge scorching (brown tips), weak stems, and poor fruit/grain quality and drought tolerance.")
        fertilizer_guidance.append("Apply Muriate of Potash (MOP) or Sulphate of Potash (SOP) at basal/fruiting stage as recommended for your crop.")
        score -= 8
    elif req.potassium_level == "Unknown":
        unknown_npk.append("Potassium (K)")

    if unknown_npk:
        needs_lab_test = True
        deficiencies.append(
            f"Missing lab measurements for {', '.join(unknown_npk)}. KisanMitra AI never invents NPK numbers — visit your nearest UP Krishi Vigyan Kendra (KVK) or Soil Testing Lab for a free/subsidized Soil Health Card."
        )

    if not fertilizer_guidance:
        fertilizer_guidance.append(
            f"Follow balanced basal NPK + organic compost for {req.crop_type}, and fine-tune exact kg/acre quantities using a Soil Health Card report."
        )

    if req.crop_type in ("Rice", "Tomato", "Potato"):
        fertilizer_guidance.append(
            "In Uttar Pradesh alluvial soils, Zinc deficiency (Khaira in Rice) is common — consider Zinc Sulphate only after verifying with a soil test."
        )

    lab_test_guidance = (
        "Laboratory Soil Test Required: Before buying bulk fertilizers, collect 500g composite soil from 6–8 zig-zag points (15 cm depth, away from bunds/trees) and test at your district KVK or UP Soil Health Card lab."
        if needs_lab_test
        else "Lab-tested values recorded. Re-test soil every 2–3 years or before changing major cropping patterns."
    )

    score = max(25, min(95, score)) if (req.ph is not None or unknown_npk != ["Nitrogen (N)", "Phosphorus (P)", "Potassium (K)"]) else None

    summary = (
        f"Assessment for {req.crop_type} on {req.soil_type}. "
        + ("Based on incomplete/untested inputs — laboratory Soil Health Card verification is recommended." if needs_lab_test else "Based on your entered soil test readings.")
    )

    return {
        "crop_type": req.crop_type,
        "soil_type": req.soil_type,
        "lab_tested": req.lab_tested,
        "needs_lab_test": needs_lab_test,
        "lab_test_guidance": lab_test_guidance,
        "health_score": score,
        "summary": summary,
        "soil_health_notes": soil_notes,
        "deficiency_explanations": deficiencies,
        "fertilizer_management": fertilizer_guidance,
        "crop_rotation_suggestions": ROTATION_MAP.get(
            req.crop_type,
            ["Rotate cereal crops with legumes (Moong, Urad, Chickpea) every season to restore soil nitrogen naturally."],
        ),
        "soil_conservation": SOIL_CONSERVATION_BASE,
    }
