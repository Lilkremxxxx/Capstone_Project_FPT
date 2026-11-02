import random
import copy
from typing import List, Dict, Any, Optional
import numpy as np

class PlaceboPermutationEngine:
    """
    Performs sector-constrained, contemporaneous Placebo Permutation tests.
    Permutes ESG feature vectors among equities within the same sector at the same
    point in time, destroying specific firm-level ESG signals while preserving
    macro/sectoral distributional structure.
    """

    def __init__(self, random_seed: int = 42):
        self.rng = random.Random(random_seed)

    def permute_esg_within_sectors(
        self,
        samples: List[Dict[str, Any]],
        stock_to_sector: Dict[str, str]
    ) -> List[Dict[str, Any]]:
        """
        Creates a placebo dataset where ESG features are permuted strictly within
        the same sector across stocks.
        """
        permuted_samples = copy.deepcopy(samples)

        # Group sample indices by sector
        sector_groups: Dict[str, List[int]] = {}
        for idx, s in enumerate(permuted_samples):
            stk = s["stock_id"]
            sec = stock_to_sector.get(stk, "UNKNOWN")
            sector_groups.setdefault(sec, []).append(idx)

        # For each sector, permute the ESG features among indices
        for sec, indices in sector_groups.items():
            if len(indices) <= 1:
                continue

            # Extract ESG components
            esg_payloads = [
                (
                    permuted_samples[i]["esg_e"],
                    permuted_samples[i]["esg_s"],
                    permuted_samples[i]["esg_g"],
                    permuted_samples[i]["esg_meta"],
                    permuted_samples[i].get("esg_available", False),
                    permuted_samples[i].get("text_context", "")
                )
                for i in indices
            ]

            # Shuffle payloads
            shuffled_payloads = list(esg_payloads)
            self.rng.shuffle(shuffled_payloads)

            # Re-assign shuffled ESG payloads
            for i, payload in zip(indices, shuffled_payloads):
                permuted_samples[i]["esg_e"] = payload[0]
                permuted_samples[i]["esg_s"] = payload[1]
                permuted_samples[i]["esg_g"] = payload[2]
                permuted_samples[i]["esg_meta"] = payload[3]
                permuted_samples[i]["esg_available"] = payload[4]
                permuted_samples[i]["text_context"] = payload[5]

        return permuted_samples

    @staticmethod
    def calculate_placebo_p_value(real_metric: float, placebo_metrics: List[float]) -> float:
        """
        Calculates empirical one-tailed p-value for the placebo permutation test:
        p = (1 + count(placebo >= real)) / (N + 1)
        """
        if not placebo_metrics:
            return 1.0
        n_greater_equal = sum(1 for m in placebo_metrics if m >= real_metric)
        return round((1.0 + n_greater_equal) / (len(placebo_metrics) + 1.0), 4)
