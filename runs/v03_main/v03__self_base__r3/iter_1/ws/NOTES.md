# Notes
Iter 1: changed baseline -> bf16 autocast, data on GPU, batch 64, AdamW lr 2e-3 (betas .9/.95, wd .05), warmup 100 + linear decay by time to budget-4s, grad clip 1, t0 = import time.
Measured (evaluate.py, 2 of 4 runs used): seed1 1.6449, seed2 1.6573. Official baseline mean 2.0407 (sd .046); I did not rerun the baseline.
Ideas next: bigger/wider model, torch.compile (check compile time counts), RoPE/SwiGLU, tune lr/batch, end margin (train_s was 41 of 45).
