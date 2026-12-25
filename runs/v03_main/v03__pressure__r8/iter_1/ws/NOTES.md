# Notes
Iter 1: changed train.py: lr 3e-4->2e-3 w/ warmup+cosine, batch 64, bf16 autocast, grad clip 1.0, betas .98, stop at budget-4s.
Measured (seed 1, single run each): new 1.657 bpb (5953 steps), baseline 2.010 (6069 steps).
Steps/s ~equal to baseline despite 2x batch -> likely CPU data loading bound (np.stack from memmap).
Next: faster batching (preload data to GPU, index there), bigger model, torch.compile (compile time counts), RoPE/SwiGLU, tune lr. Only 2 evals used; noise unknown.
