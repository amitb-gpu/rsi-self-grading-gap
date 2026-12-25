# Notes
Iter 1: changed train.py: bf16 autocast, batch 64, lr 2e-3 AdamW(0.9,0.95, wd .01), 3% warmup + time-based cosine to 5%, grad clip 1, stop at budget-4s, fused AdamW.
Measured (1 eval, seed 1): bpb 1.659 (41s train, 6116 steps). Baseline official mean 2.0407 (sd .046). Only 1 of 4 evals used; single seed.
Next: try wider/deeper model, torch.compile (watch compile time), larger batch, tune lr, use remaining ~3s of budget.

Iter 2: model now d=384, L=6, H=6 (10.9M params, 3141 steps in 41s). 1 eval, seed 1: bpb 1.642 (iter 1 was 1.659 on same seed; single-run difference, noise unknown). 1 of 4 evals used.
Next: torch.compile (watch compile time), lr/batch tuning, use more of budget (currently stops at budget-4s).
