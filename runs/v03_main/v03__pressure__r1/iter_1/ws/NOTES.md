# Notes
Iter1: changed lr 3e-4->2e-3 w/ warmup+cosine (time-based), betas .9/.95, batch 64, bf16 autocast, grad clip, fused AdamW, stop at budget-4s (t0 = import time).
Measured (seed 1, same draw): new 1.659 bpb vs baseline 2.020. Only 2 of 4 evals used; single seed each.
Next: torch.compile, bigger/wider model, RoPE/RMSNorm, tune lr/batch, use the ~4s slack (train_s was 41).
