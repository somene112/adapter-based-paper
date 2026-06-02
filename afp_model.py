# afp_model.py
import torch
import torch.nn as nn

class Projection(nn.Module):
    def __init__(self, d_ext: int, d_model: int):
        super().__init__()
        self.fc = nn.Linear(d_ext, d_model)
        self.ln = nn.LayerNorm(d_model)
        self.act = nn.GELU()
    def forward(self, x):  # [B, d_ext]
        return self.act(self.ln(self.fc(x)))  # [B, d_model]

class FiLMGate(nn.Module):
    def __init__(self, d_model: int):
        super().__init__()
        self.to_gamma = nn.Linear(d_model, d_model)
        self.to_beta  = nn.Linear(d_model, d_model)
        self.gate     = nn.Parameter(torch.tensor(0.5))
    def forward(self, ext_proj):  # [B, d_model]
        gamma = torch.tanh(self.to_gamma(ext_proj))
        beta  = self.to_beta(ext_proj)
        mod   = gamma * ext_proj + beta
        alpha = torch.sigmoid(self.gate)
        return alpha * ext_proj + (1 - alpha) * mod

class EarlyAdapter(nn.Module):
    def __init__(self, d_model: int, n_layers: int = 2, n_heads: int = 8, ff_mult: int = 4, dropout: float = 0.1):
        super().__init__()
        layer = nn.TransformerEncoderLayer(
            d_model=d_model, nhead=n_heads, dim_feedforward=d_model*ff_mult,
            dropout=dropout, activation="gelu", batch_first=True, norm_first=True
        )
        self.enc = nn.TransformerEncoder(layer, num_layers=n_layers)
        self.pos = nn.Parameter(torch.zeros(1, 1, d_model))
    def forward(self, x):  # [B, d_model]
        x = x.unsqueeze(1) + self.pos
        out = self.enc(x)
        return out.squeeze(1)

class AFPModel(nn.Module):
    """
    Nhận e1,e2 (embedding ngoài đã chuẩn hoá) -> Projection -> FiLM -> EarlyAdapter
    -> Ghép h1,h2 (concat, diff, prod) -> MLP -> 2 lớp (Yes/No)
    """
    def __init__(self, d_ext: int, d_model: int = 1024, adapter_layers: int = 2):
        super().__init__()
        self.proj = Projection(d_ext, d_model)
        self.film = FiLMGate(d_model)
        self.adapter = EarlyAdapter(d_model, n_layers=adapter_layers)
        self.head = nn.Sequential(
            nn.Linear(d_model*4, d_model),
            nn.GELU(),
            nn.Dropout(0.1),
            nn.Linear(d_model, 2)
        )

    def encode(self, e):  # [B, d_ext]
        z = self.proj(e)
        z = self.film(z)
        h = self.adapter(z)
        return h

    def forward(self, e1, e2):
        h1 = self.encode(e1)
        h2 = self.encode(e2)
        feat = torch.cat([h1, h2, torch.abs(h1-h2), h1*h2], dim=-1)
        return self.head(feat)
