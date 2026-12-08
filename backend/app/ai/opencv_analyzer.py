from typing import Any, Dict, Tuple
import cv2
import numpy as np


def analyze_leaf_image_opencv(image_bytes: bytes) -> Tuple[np.ndarray, Dict[str, Any]]:
    """Decode and preprocess any uploaded crop/leaf/ear photograph with OpenCV and extract visual symptom metrics."""
    nparr = np.frombuffer(image_bytes, np.uint8)
    bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
    if bgr is None or bgr.size == 0:
        raise ValueError("Invalid or corrupted image file. Please upload a valid JPG or PNG photograph.")

    resized = cv2.resize(bgr, (224, 224), interpolation=cv2.INTER_AREA)

    # Mild CLAHE normalization on luminance for outdoor daylight/shadow consistency
    lab = cv2.cvtColor(resized, cv2.COLOR_BGR2LAB)
    l_chan, a_chan, b_chan = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l_eq = clahe.apply(l_chan)
    enhanced_bgr = cv2.cvtColor(cv2.merge((l_eq, a_chan, b_chan)), cv2.COLOR_LAB2BGR)

    hsv = cv2.cvtColor(enhanced_bgr, cv2.COLOR_BGR2HSV)
    total_pixels = float(224 * 224)

    # Healthy green foliage (Hue 32-92)
    green_mask = cv2.inRange(hsv, np.array([32, 35, 35]), np.array([92, 255, 255]))
    # Yellowing / chlorosis / golden dry grain (Hue 18-31)
    yellow_mask = cv2.inRange(hsv, np.array([18, 45, 55]), np.array([31, 255, 255]))
    # Rust / orange-brown spots (Hue 5-18)
    rust_brown_mask = cv2.inRange(hsv, np.array([4, 45, 40]), np.array([18, 255, 200]))
    # Dark / black smut (kanki) / severe necrotic blotches (very low Value or dark brown-black)
    dark_smut_mask = cv2.inRange(hsv, np.array([0, 0, 5]), np.array([179, 255, 52]))
    necrotic_mask = cv2.bitwise_or(rust_brown_mask, dark_smut_mask)
    # White powdery / fungal coating
    white_patch_mask = cv2.inRange(hsv, np.array([0, 0, 195]), np.array([179, 45, 255]))

    num_labels, _, stats, _ = cv2.connectedComponentsWithStats(necrotic_mask, connectivity=8)
    spot_count = sum(1 for i in range(1, num_labels) if 12 <= stats[i, cv2.CC_STAT_AREA] <= 5500)

    gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
    focus_variance = float(cv2.Laplacian(gray, cv2.CV_64F).var())

    green_pct = round(float(np.count_nonzero(green_mask)) / total_pixels * 100.0, 2)
    yellow_pct = round(float(np.count_nonzero(yellow_mask)) / total_pixels * 100.0, 2)
    rust_pct = round(float(np.count_nonzero(rust_brown_mask)) / total_pixels * 100.0, 2)
    dark_smut_pct = round(float(np.count_nonzero(dark_smut_mask)) / total_pixels * 100.0, 2)
    necrotic_pct = round(float(np.count_nonzero(necrotic_mask)) / total_pixels * 100.0, 2)
    white_pct = round(float(np.count_nonzero(white_patch_mask)) / total_pixels * 100.0, 2)

    metrics: Dict[str, Any] = {
        "green_healthy_pct": green_pct,
        "yellow_chlorosis_pct": yellow_pct,
        "rust_brown_pct": rust_pct,
        "dark_smut_pct": dark_smut_pct,
        "necrotic_spot_pct": necrotic_pct,
        "white_patch_pct": white_pct,
        "detected_spot_clusters": int(spot_count),
        "image_sharpness_score": round(focus_variance, 1),
        "low_foliage_visibility": bool(green_pct + yellow_pct + dark_smut_pct + rust_pct < 12.0),
    }

    rgb_image = cv2.cvtColor(enhanced_bgr, cv2.COLOR_BGR2RGB)
    return rgb_image, metrics
