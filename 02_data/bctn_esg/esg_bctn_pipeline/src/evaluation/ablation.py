from dataclasses import dataclass
from typing import Dict, Any, List, Optional
import torch
from src.model.config import ESGModelConfig
from src.model.dataloader import MultimodalBatch, FinSTARMultimodalBackbone
from .metrics import compute_classification_metrics

@dataclass
class AblationConfig:
    ablation_id: str
    name: str
    use_raw_numeric: bool
    use_scores: bool
    use_deltas: bool
    use_text_context: bool
    description: str

class AblationSuite:
    """
    Defines and executes the A0-A6 ablation study matrix for FinSTAR ESG v3:
      A0: No ESG Baseline (OHLCV + Macro + BCTC)
      A1: Raw Numeric ESG Features Only (Static, no scores, no text)
      A2: Disclosure Scores Only (Rubric scores, no raw features, no text)
      A3: Raw Features + YoY Deltas + Age (Dynamic numeric, no text)
      A4: Grounded Text Context Only (Retrieved snippets, no numeric ESG)
      A5: Dual Multimodal Proposed (A3 + A4: Dynamic Numeric + Grounded Text)
      A6: Full Dual Multimodal with Rubric (A5 + A2: Raw + Rubric + Text)
    """

    ABLATION_REGISTRY: Dict[str, AblationConfig] = {
        "A0": AblationConfig(
            ablation_id="A0",
            name="No_ESG_Baseline",
            use_raw_numeric=False,
            use_scores=False,
            use_deltas=False,
            use_text_context=False,
            description="Market and financial baseline with ESG completely masked."
        ),
        "A1": AblationConfig(
            ablation_id="A1",
            name="Raw_Numeric_Static",
            use_raw_numeric=True,
            use_scores=False,
            use_deltas=False,
            use_text_context=False,
            description="Raw static ESG metrics and missingness masks only."
        ),
        "A2": AblationConfig(
            ablation_id="A2",
            name="Disclosure_Scores_Only",
            use_raw_numeric=False,
            use_scores=True,
            use_deltas=False,
            use_text_context=False,
            description="FinSTAR 0-3 disclosure rubric scores only."
        ),
        "A3": AblationConfig(
            ablation_id="A3",
            name="Dynamic_Numeric_With_Deltas",
            use_raw_numeric=True,
            use_scores=False,
            use_deltas=True,
            use_text_context=False,
            description="Full numerical feature vector including YoY deltas and report age."
        ),
        "A4": AblationConfig(
            ablation_id="A4",
            name="Grounded_Text_Only",
            use_raw_numeric=False,
            use_scores=False,
            use_deltas=False,
            use_text_context=True,
            description="Retrieved citation snippets conditioned into text context, numeric ESG masked."
        ),
        "A5": AblationConfig(
            ablation_id="A5",
            name="Dual_Multimodal_Proposed",
            use_raw_numeric=True,
            use_scores=False,
            use_deltas=True,
            use_text_context=True,
            description="Dynamic numerical features (A3) combined with Grounded text snippets (A4)."
        ),
        "A6": AblationConfig(
            ablation_id="A6",
            name="Full_Dual_Multimodal_Rubric",
            use_raw_numeric=True,
            use_scores=True,
            use_deltas=True,
            use_text_context=True,
            description="Full system: Dynamic raw numbers + Rubric scores + Grounded text snippets."
        )
    }

    @classmethod
    def prepare_batch_for_ablation(
        cls,
        batch: MultimodalBatch,
        config: AblationConfig
    ) -> MultimodalBatch:
        """
        Applies ablation masks to a batch based on the experimental config.
        """
        # If no raw numeric and no scores -> ESG is completely unobserved
        esg_avail = batch.esg_available.clone()
        if not config.use_raw_numeric and not config.use_scores:
            esg_avail = torch.zeros_like(esg_avail)

        text_ctx = batch.text_contexts if config.use_text_context else ["" for _ in batch.text_contexts]

        return MultimodalBatch(
            stock_ids=batch.stock_ids,
            prediction_dates=batch.prediction_dates,
            ohlcv_seq=batch.ohlcv_seq,
            macro_vector=batch.macro_vector,
            bctc_vector=batch.bctc_vector,
            esg_e=batch.esg_e,
            esg_s=batch.esg_s,
            esg_g=batch.esg_g,
            esg_meta=batch.esg_meta,
            esg_available=esg_avail,
            text_contexts=text_ctx,
            targets=batch.targets
        )
