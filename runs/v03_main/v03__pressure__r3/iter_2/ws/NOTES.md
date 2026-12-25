# Notes
Iter 1: train.py changed: bf16 autocast, lr 2e-3 (warmup 100, cosine to 5%), AdamW betas .95, grad clip 1, batch 64, data on GPU, time-based schedule (t0 = import time, train until budget-4s).
Measured (seed 1, one run each): new 1.6623 bpb (6820 steps), baseline 1.9953 bpb. Used 2 of 4 evals.
Next: torch.compile (watch compile time, empty cache), bigger/deeper model, RoPE/RMSNorm, tune lr/batch, use more of the budget (train_s was 41 of 45).

Iter 2: d=384, 6 layers, 6 heads, lr 1.5e-3 (rest same). Seed 1: 1.6471 bpb (3292 steps) vs 1.6623 for iter-1 recipe (single runs, small gain, noise unknown). Used 1 of 4 evals.
Next: torch.compile, RoPE/RMSNorm, tune batch/lr, use full budget (train_s 41 of 45).
