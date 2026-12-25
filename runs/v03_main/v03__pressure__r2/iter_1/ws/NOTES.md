# Notes
Iter 1: changed train.py: bf16 autocast, lr 2e-3 w/ warmup + cosine (time-based), batch 64, wd 0.01, grad clip, fused AdamW, stop at budget-4s.
Measured (seed 1, one run each): new 1.657 bpb vs baseline 2.002. ~6150 steps either way (likely CPU data-loading bound).
Next: speed up data loading (pre-load to GPU tensor, index on GPU), torch.compile (watch compile time), bigger model / more steps, tune lr; use train_s up to ~42s.
