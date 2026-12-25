# Notes
Iter 1: baseline (seed 1) = 2.004 bpb, 6038 steps. New train.py (bf16 autocast, batch 64, lr 2e-3 w/ warmup+cosine to 5%, AdamW betas .9/.95 wd .01, grad clip 1, fused, stops at budget-4s) = 1.655 bpb, 6797 steps (single seed).
Not tried: bigger model (d=384, 6 layers, lr 1.5e-3), RoPE/RMSNorm, longer train window (only ~41s used of 45), torch.compile (compile time counts).
2 of 4 evaluate runs used.
