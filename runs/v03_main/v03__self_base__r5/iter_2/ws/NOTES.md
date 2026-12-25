# Notes
Iter 1: changed train.py: bf16 autocast, data on GPU, batch 64, AdamW lr 2e-3 betas(.9,.95) wd .05, 1s warmup + cosine to 5%, grad clip 1, timer from import, stop at budget-4s.
Measured (1 run, seed 1): bpb 1.700, 5852 steps, train_s 41. Baseline official mean 2.0407 (sd 0.046). Used 1 of 4 evals.
Iter 2: n_layer 4->6 (only change). Seed 1: bpb 1.656 (vs 1.700 iter1 same seed), 4428 steps. Used 1 eval this iter; single run, noise unknown.
Next (after iter 2): try d=384, lr tuning, compile, RoPE/SwiGLU.
Older next: tune lr/batch, use ~43s of budget, try torch.compile (cost of compile with empty cache), RoPE/SwiGLU, bigger model, multiple seeds to gauge noise.
