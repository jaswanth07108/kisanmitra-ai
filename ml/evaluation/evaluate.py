"""
Evaluate a trained KisanMitra AI MobileNetV2 checkpoint on held-out test set
and/or real-world field photographs. Outputs accuracy, precision, recall, F1-score,
and a confusion matrix (JSON + PNG).
"""
import argparse
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import classification_report, confusion_matrix
from torch.utils.data import DataLoader
from torchvision import datasets, models, transforms


def evaluate_model(weights_path: Path, test_dir: Path, output_dir: Path) -> None:
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    checkpoint = torch.load(weights_path, map_location=device, weights_only=True)
    class_names = checkpoint["class_names"]

    model = models.mobilenet_v2(weights=None)
    in_features = model.classifier[1].in_features
    model.classifier = nn.Sequential(nn.Dropout(p=0.3), nn.Linear(in_features, len(class_names)))
    model.load_state_dict(checkpoint["model_state_dict"])
    model.to(device)
    model.eval()

    eval_tf = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
    ])
    test_ds = datasets.ImageFolder(test_dir, transform=eval_tf)
    loader = DataLoader(test_ds, batch_size=32, shuffle=False, num_workers=0)

    y_true = []
    y_pred = []
    with torch.no_grad():
        for images, labels in loader:
            images = images.to(device)
            preds = model(images).argmax(dim=1).cpu().numpy()
            y_pred.extend(preds.tolist())
            y_true.extend(labels.numpy().tolist())

    report = classification_report(
        y_true,
        y_pred,
        target_names=test_ds.classes,
        output_dict=True,
        zero_division=0,
    )
    cm = confusion_matrix(y_true, y_pred)

    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / "evaluation_report.json"
    report_path.write_text(
        json.dumps(
            {
                "test_dir": str(test_dir),
                "total_samples": len(y_true),
                "accuracy": report["accuracy"],
                "macro_precision": report["macro avg"]["precision"],
                "macro_recall": report["macro avg"]["recall"],
                "macro_f1": report["macro avg"]["f1-score"],
                "per_class": report,
                "confusion_matrix": cm.tolist(),
            },
            indent=2,
        ),
        encoding="utf-8",
    )

    fig, ax = plt.subplots(figsize=(8, 6))
    im = ax.imshow(cm, cmap="Greens")
    ax.set_xticks(np.arange(len(test_ds.classes)))
    ax.set_yticks(np.arange(len(test_ds.classes)))
    ax.set_xticklabels(test_ds.classes, rotation=45, ha="right", fontsize=8)
    ax.set_yticklabels(test_ds.classes, fontsize=8)
    ax.set_xlabel("Predicted Label")
    ax.set_ylabel("True Label")
    ax.set_title("KisanMitra AI Disease Detection Confusion Matrix")
    fig.colorbar(im, ax=ax)
    plt.tight_layout()
    fig.savefig(output_dir / "confusion_matrix.png", dpi=150)
    plt.close(fig)

    print(f"Accuracy: {report['accuracy']:.4f} | Macro F1: {report['macro avg']['f1-score']:.4f}")
    print(f"Saved report to {report_path} and confusion_matrix.png to {output_dir}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Evaluate MobileNetV2 disease classifier")
    parser.add_argument("--weights", type=Path, default=Path(__file__).resolve().parent.parent / "models" / "kisanmitra_mobilenetv2.pt")
    parser.add_argument("--test-dir", type=Path, required=True, help="Held-out PlantVillage test/ or real field-photo directory")
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent / "results")
    args = parser.parse_args()
    evaluate_model(args.weights, args.test_dir, args.output_dir)
