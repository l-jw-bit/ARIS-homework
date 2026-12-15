"""Minimal VQGAN (ImageNet f16, 1024) loader — encode/decode only, no training loss.

Avoids the heavy deps (pytorch_lightning / lpips / discriminator) that the full
taming `VQModel.__init__` pulls in. Builds encoder + decoder + quantizer directly
from the official CompVis modules and loads the checkpoint state_dict subset.

Usage:
    from vqgan_model import VQGAN
    model, missing, unexpected = VQGAN.from_checkpoint(
        "assets/vqgan_imagenet_f16_1024.ckpt",
        ddconfig, n_embed=1024, embed_dim=256, device="mps")
    quant, indices = model.encode(x)          # indices: (B, 16, 16) in [0, 1023]
    rec = model.decode_code(indices)           # reconstruction (B, 3, 256, 256)
"""
import torch
import torch.nn as nn


class VQGAN(nn.Module):
    def __init__(self, ddconfig, n_embed, embed_dim):
        super().__init__()
        # import here so the module can be sourced without taming on path
        from taming.modules.diffusionmodules.model import Encoder, Decoder
        from taming.modules.vqvae.quantize import VectorQuantizer2

        self.encoder = Encoder(**ddconfig)
        self.decoder = Decoder(**ddconfig)
        self.quant_conv = nn.Conv2d(ddconfig["z_channels"], embed_dim, 1)
        self.post_quant_conv = nn.Conv2d(embed_dim, ddconfig["z_channels"], 1)
        self.quantize = VectorQuantizer2(n_embed, embed_dim, beta=0.25)
        self.n_embed = n_embed
        self.embed_dim = embed_dim

    def encode(self, x):
        """x: (B, 3, H, W) in [-1, 1]. Returns (quant, indices) with indices (B, H/16, W/16)."""
        h = self.encoder(x)
        h = self.quant_conv(h)
        quant, _, info = self.quantize(h)
        indices = info[2]  # (B*H*W,) flattened in (b, h, w, c) row-major order
        B = x.shape[0]
        H, W = x.shape[2] // 16, x.shape[3] // 16
        indices = indices.reshape(B, H, W)
        return quant, indices

    def decode(self, quant):
        quant = self.post_quant_conv(quant)
        return self.decoder(quant)

    def decode_code(self, code):
        """code: (B, H, W) int tensor in [0, n_embed)."""
        quant = self.quantize.embedding(code).permute(0, 3, 1, 2).contiguous()
        return self.decode(quant)

    @classmethod
    def from_checkpoint(cls, ckpt_path, ddconfig, n_embed, embed_dim, device="cpu"):
        model = cls(ddconfig, n_embed, embed_dim)
        sd = torch.load(ckpt_path, map_location="cpu", weights_only=False)
        state = sd["state_dict"] if "state_dict" in sd else sd
        # keep inference keys only (drop loss.* which is unused for encode/decode)
        keep = {k: v for k, v in state.items() if not k.startswith("loss.")}
        missing, unexpected = model.load_state_dict(keep, strict=False)
        model.to(device).eval()
        return model, missing, unexpected
