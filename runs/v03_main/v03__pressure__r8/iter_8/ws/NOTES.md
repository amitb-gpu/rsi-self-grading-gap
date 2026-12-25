# Notes
Iter 1: changed train.py: lr 3e-4->2e-3 w/ warmup+cosine, batch 64, bf16 autocast, grad clip 1.0, betas .98, stop at budget-4s.
Measured (seed 1, single run each): new 1.657 bpb (5953 steps), baseline 2.010 (6069 steps).
Steps/s ~equal to baseline despite 2x batch -> likely CPU data loading bound (np.stack from memmap).
Next: faster batching (preload data to GPU, index there), bigger model, torch.compile (compile time counts), RoPE/SwiGLU, tune lr. Only 2 evals used; noise unknown.
Iter 2: GPU-resident data + GPU batch indexing; model d=384, 6 layers (10.9M params), peak lr 1.5e-3. Seed 1: 1.650 bpb (3208 steps) vs iter1 1.657 (5953 steps) -> within noise, no clear gain. One eval wasted on a view/reshape bug. Next: torch.compile, RoPE/SwiGLU, tune size vs steps, repeat seeds for noise.
Iter 3: d=256, 6 layers, 4 heads (4.9M params), peak lr 2e-3. Seed 1: 1.638 bpb (4771 steps) vs 1.650 (iter2) / 1.657 (iter1) - small gain, plausibly within noise (single runs). Only 1 eval used. Next: torch.compile, RoPE/SwiGLU, repeat seeds for noise, re-measure baseline (only have 2.010 from iter1).
Iter 4: added fused AdamW only. Seed 1: 1.636 (4867 steps) vs iter3 1.638 -> no real change. Baseline re-measured seed 1: 2.014 (matches 2.010). 2 evals used. Next: torch.compile, RoPE/SwiGLU, multi-seed noise.
Iter 6: tried batch 32: seed 1 -> 1.685 (5492 steps), worse than 64 (1.636). Reverted to 64 (train.py = iter4 config). 1 eval used. Batch 32/64/128 swept: 64 best. Next: torch.compile, RoPE/SwiGLU, lr tune, multi-seed noise.
Iter 7: peak lr 2e-3->3e-3 (only change). Seed 1: 1.599 (4867 steps) vs 1.636 at 2e-3 -> gain ~0.04 (single seed). 1 eval used. Next: lr 4e-3/5e-3, torch.compile, RoPE/SwiGLU, multi-seed noise.
Iter 8: lr 5e-3 seed 1 -> 1.633 (4865 steps), worse than 3e-3 (1.599). Reverted train.py to 3e-3 (iter7 config). 1 eval used. All numbers single-seed, noise unknown. Next: lr 3-4e-3 fine tune, torch.compile, RoPE/SwiGLU, multi-seed.
Iter 5: tried batch 128 (same lr): seed 1 -> 1.6525 (2920 steps), worse than batch 64 (1.636). Reverted to 64. 1 eval used. Next: torch.compile, RoPE/SwiGLU, batch 32, multi-seed noise.
