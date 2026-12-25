# Notes
Iter 1: changed baseline -> bf16 autocast, batch 64, AdamW lr 2e-3 betas(.9,.95) wd .01, 1s warmup + cosine to 5%, grad clip 1, fused, t0 = import time, stop at budget-4s.
Measured (1 eval, seed 1): bpb 1.665 (6143 steps, train_s 41). Baseline official mean 2.0407 (sd 0.046). Used 1 of 4 evals.
Next: try torch.compile (compile time counts), larger model/d=384, RoPE/SwiGLU, tune lr, stop closer to budget (~2s margin), multiple seeds.
