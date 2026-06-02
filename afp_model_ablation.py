import torch
import torch.nn as nn

from afp_model import Projection, FiLMGate, EarlyAdapter


class AFPAblationModel(nn.Module):
    """
    AFP variants for ablation study.

    Variants:
    - full: Projection + FiLM + EarlyAdapter + Fusion Head
    - no_film: Projection + EarlyAdapter + Fusion Head
    - no_adapter: Projection + FiLM + Fusion Head
    """

    def __init__(
        self,
        d_ext: int,
        d_model: int = 1024,
        adapter_layers: int = 2,
        variant: str = "full",
    ):
        super().__init__()

        if variant not in {"full", "no_film", "no_adapter"}:
            raise ValueError(f"Unknown variant: {variant}")

        self.variant = variant
        self.proj = Projection(d_ext, d_model)

        self.film = None
        if variant != "no_film":
            self.film = FiLMGate(d_model)

        self.adapter = None
        if variant != "no_adapter":
            self.adapter = EarlyAdapter(d_model, n_layers=adapter_layers)

        self.head = nn.Sequential(
            nn.Linear(d_model * 4, d_model),
            nn.GELU(),
            nn.Dropout(0.1),
            nn.Linear(d_model, 2),
        )

    def encode(self, e):
        z = self.proj(e)

        if self.film is not None:
            z = self.film(z)

        if self.adapter is not None:
            z = self.adapter(z)

        return z

    def forward(self, e1, e2):
        h1 = self.encode(e1)
        h2 = self.encode(e2)

        feat = torch.cat(
            [
                h1,
                h2,
                torch.abs(h1 - h2),
                h1 * h2,
            ],
            dim=-1,
        )

        return self.head(feat)