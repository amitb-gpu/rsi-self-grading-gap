# Notes
Iter 1: changed train.py: bf16 autocast, data on GPU, batch 64, AdamW lr 2e-3 betas(.9,.95) wd .01, warmup 4% + cosine to 5%, grad clip 1, time-based schedule, stop at budget-4s, t0 = import time.
Measured: evaluate.py --seed 1 -> bpb 1.646 (6824 steps, train_s 41). Baseline mean 2.0407 (official). 1 of 4 evals used.
Iter 2: train.py now d=384, 6 layers, 6 heads, stop at budget-3s (rest as iter 1). Eval seed 2 -> bpb 1.6447 (3378 steps, train_s 42). Iter 1's small model got 1.646 on seed 1, so the bigger model is about equal (different seeds; baseline seed std is 0.046, so this is within noise). 1 eval used in iter 2. Next for iter 3: torch.compile, RMSNorm/rotary, lr tuning for the larger model, compare on the same seed.
(Iter 1 next-list:) try larger/wider model, RMSNorm/rotary, torch.compile (watch compile time), tune lr/batch, use the ~4s slack (stop at budget-2.5).
