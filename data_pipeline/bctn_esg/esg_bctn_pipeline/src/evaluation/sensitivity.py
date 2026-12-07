import numpy as np
from typing import List, Dict, Any, Tuple
from scipy.stats import spearmanr, kendalltau

class RubricSensitivityAnalyzer:
    """
    Evaluates scoring sensitivity against weight perturbations and coverage thresholds.
    Measures Spearman rank correlation and Kendall's tau to confirm score robustness.
    """

    @staticmethod
    def perturb_weights(
        raw_pillar_scores: List[Dict[str, float]],
        weight_perturbations: List[Tuple[float, float, float]]
    ) -> Dict[str, Any]:
        """
        raw_pillar_scores: list of dicts with keys 'e_score', 's_score', 'g_score'
        weight_perturbations: list of (w_e, w_s, w_g) tuples summing to 1.0
        """
        # Baseline is 35/35/30
        baseline_scores = [
            0.35 * s["e_score"] + 0.35 * s["s_score"] + 0.30 * s["g_score"]
            for s in raw_pillar_scores
        ]

        results = []
        for w_e, w_s, w_g in weight_perturbations:
            pert_scores = [
                w_e * s["e_score"] + w_s * s["s_score"] + w_g * s["g_score"]
                for s in raw_pillar_scores
            ]

            spearman_corr, _ = spearmanr(baseline_scores, pert_scores)
            kendall_corr, _ = kendalltau(baseline_scores, pert_scores)

            results.append({
                "weights": (w_e, w_s, w_g),
                "spearman_rho": round(float(spearman_corr), 4),
                "kendall_tau": round(float(kendall_corr), 4)
            })

        if results:
            rho_values = []
            for r in results:
                rho_values.append(r["spearman_rho"])
            min_rho = min(rho_values)
            avg_rho = np.mean(rho_values)
        else:
            min_rho = 1.0
            avg_rho = 1.0

        return {
            "perturbation_count": len(results),
            "min_spearman_rho": min_rho,
            "mean_spearman_rho": round(float(avg_rho), 4),
            "is_stable": (min_rho >= 0.90),
            "detailed_results": results
        }
