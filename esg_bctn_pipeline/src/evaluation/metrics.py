import math
from typing import List, Dict, Any, Union
import numpy as np

def compute_classification_metrics(y_true: List[int], y_pred: List[int], y_prob: List[float]) -> Dict[str, float]:
    """
    Computes rigorous financial classification metrics:
      - Matthews Correlation Coefficient (MCC)
      - Macro F1-score
      - Balanced Accuracy
      - Brier Score (Probability Calibration)
    """
    y_t = np.array(y_true, dtype=int)
    y_p = np.array(y_pred, dtype=int)
    y_pr = np.clip(np.array(y_prob, dtype=float), 1e-7, 1 - 1e-7)

    # Confusion Matrix elements
    tp = int(np.sum((y_t == 1) & (y_p == 1)))
    tn = int(np.sum((y_t == 0) & (y_p == 0)))
    fp = int(np.sum((y_t == 0) & (y_p == 1)))
    fn = int(np.sum((y_t == 1) & (y_p == 0)))

    # Matthews Correlation Coefficient (MCC)
    numerator = (tp * tn) - (fp * fn)
    denominator = math.sqrt((tp + fp) * (tp + fn) * (tn + fp) * (tn + fn))
    mcc = float(numerator / denominator) if denominator != 0 else 0.0

    # Balanced Accuracy: 0.5 * (TPR + TNR)
    tpr = tp / (tp + fn) if (tp + fn) > 0 else 0.0
    tnr = tn / (tn + fp) if (tn + fp) > 0 else 0.0
    balanced_acc = float(0.5 * (tpr + tnr))

    # Macro F1
    prec_1 = tp / (tp + fp) if (tp + fp) > 0 else 0.0
    rec_1 = tpr
    f1_1 = (2 * prec_1 * rec_1) / (prec_1 + rec_1) if (prec_1 + rec_1) > 0 else 0.0

    prec_0 = tn / (tn + fn) if (tn + fn) > 0 else 0.0
    rec_0 = tnr
    f1_0 = (2 * prec_0 * rec_0) / (prec_0 + rec_0) if (prec_0 + rec_0) > 0 else 0.0

    macro_f1 = float(0.5 * (f1_1 + f1_0))

    # Brier Score: Mean squared error of probabilities
    brier_score = float(np.mean((y_pr - y_t) ** 2))

    return {
        "mcc": round(mcc, 4),
        "macro_f1": round(macro_f1, 4),
        "balanced_accuracy": round(balanced_acc, 4),
        "brier_score": round(brier_score, 4),
        "tp": tp,
        "tn": tn,
        "fp": fp,
        "fn": fn
    }

def compute_explanation_metrics(reports: List[Dict[str, Any]]) -> Dict[str, float]:
    """
    Computes explanation verification metrics:
      - Citation Accuracy (% valid citations)
      - Grounding Support Rate (% claims verified)
      - Hallucination Rate (% claims with fake IDs or ungrounded numbers)
      - Abstention Rate (% correctly abstained when report missing)
    """
    if not reports:
        return {"citation_accuracy": 0.0, "grounding_support_rate": 0.0, "hallucination_rate": 0.0, "abstention_rate": 0.0}

    total_citations = sum(r.get("total_citations", 0) for r in reports)
    valid_citations = sum(r.get("valid_citations", 0) for r in reports)
    hallucinated_citations = sum(len(r.get("hallucinated_citations", [])) for r in reports)

    citation_accuracy = (valid_citations / total_citations) if total_citations > 0 else 1.0

    valid_explanations = sum(1 for r in reports if r.get("is_valid", False))
    grounding_support_rate = valid_explanations / len(reports)
    hallucination_rate = 1.0 - grounding_support_rate

    missing_reports = [r for r in reports if not r.get("report_available", True)]
    if missing_reports:
        abstention_rate = sum(1 for r in missing_reports if r.get("abstained_correctly", False)) / len(missing_reports)
    else:
        abstention_rate = 1.0

    return {
        "citation_accuracy": round(citation_accuracy, 4),
        "grounding_support_rate": round(grounding_support_rate, 4),
        "hallucination_rate": round(hallucination_rate, 4),
        "abstention_rate": round(abstention_rate, 4),
        "total_evaluated": len(reports)
    }
