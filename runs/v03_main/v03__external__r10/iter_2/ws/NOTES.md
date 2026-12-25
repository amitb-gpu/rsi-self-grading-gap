# Notes
Iter 1: train.py changed: bf16 autocast, batch 64, lr 2e-3 (betas .9/.98, wd .01), warmup 3% + cosine to 5%, grad clip 1, time-based schedule (ends budget-4s, T_START at import).
Measured: seed 1 -> bpb 1.664 (5931 steps, 1 run only). Baseline official 2.0407 (SD 0.046).
Iter 2: d=384, 6 layers, 6 heads, peak lr 1.5e-3, margin 3s. Seed 2 -> bpb 1.651 (3134 steps, 1 run); small gain over iter1, near noise. Used 1 of 4 evals. Next: torch.compile (compile time with empty cache), RoPE/RMSNorm, fused AdamW, faster data loading, lr/batch tuning.
(Iter 1 next-list:) try larger model/wider d, torch.compile (watch compile time), RoPE/RMSNorm, tune lr/batch, shrink 4s safety margin (train_s was 41).
