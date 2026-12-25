# Notes
Iter1: rewrote train loop: bf16 autocast, data on GPU, batch 64, lr 2e-3 w/ warmup + cosine (time-based), grad clip, fused AdamW, stop at budget-5s. One eval (seed 1): bpb 1.640 (6806 steps, train_s 40). Baseline official 2.0407.
Iter2: (a) d=384,6L,6H lr1.5e-3: bpb 1.6474 (3315 steps) worse than d=256. (b) reverted to d=256/4L, lr 2e-3, margin 3.5s (train_s 41.5): bpb 1.6402 (seed 3, 7061 steps), ~same as iter1. Current train.py = (b). 2 of 4 evals used in iter2.
Iter2 next: bigger model not worth it at this throughput; try compile, RoPE/RMSNorm/SwiGLU, batch 128 + higher lr, lr/wd sweep.
(Iter1) Next: try torch.compile (watch compile time), bigger model/batch, RoPE/RMSNorm, lr sweep, shrink 5s margin (train_s was 40 of 45). Only 1 of 4 evals used.
