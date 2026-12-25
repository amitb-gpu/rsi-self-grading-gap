# Notes
Iter1: changed baseline to bf16 autocast, GPU-resident data, batch 64, AdamW lr 2e-3 (betas .9/.95, wd .05), warmup 100 + cosine to 5%, grad clip 1, fused, time measured from import, stops at budget-5s (train_s 40).
Measured (1 eval, seed 1): val bpb 1.668 (6209 steps). Baseline official 2.0407 (SD 0.046).
Next: try bigger model (d=384/6 layers), stop closer to budget (-3s), RoPE, torch.compile (watch compile time). Only 1 of 4 evals used; single-run noise unknown.
