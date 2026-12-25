# Notes
Iter 1: changed train.py: bf16 autocast, GPU-side batch sampling, batch 64, lr 2e-3 w/ warmup+cosine, betas (.9,.98), wd 0.01, grad clip 1, fused AdamW, timing from import, stop at budget-4s.
Measured (evaluate.py, 2 runs): seeds 1,2 -> 1.6434, 1.6441 bpb. Baseline not re-run; official mean 2.0407 (sd 0.0457).
Next: bigger model (d=384/6 layers?), tune lr/batch, torch.compile (watch compile time), use more of the budget (train_s was 41 of 45).
