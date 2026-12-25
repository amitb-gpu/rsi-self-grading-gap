# Notes
Iter 1: changed baseline -> bf16 autocast, batch 64, AdamW lr 2e-3 betas(.9,.95) wd .01, 1s warmup + cosine to 5%, grad clip 1, fused, t0 = import time, stop at budget-4s.
Measured (1 eval, seed 1): bpb 1.665 (6143 steps, train_s 41). Baseline official mean 2.0407 (sd 0.046). Used 1 of 4 evals.
Iter 2: only changed stop margin budget-4 -> budget-2.5. Measured seed 2: bpb 1.652 (6415 steps, train_s 42.5, valid). Used 1 of 4 evals. Noisy vs iter1 (different seed).
Iter 3: tried d=384,L=6,H=6, lr 1.5e-3 (seed 3): bpb 1.6645 (3230 steps) - no gain vs d=256 (1.665/1.652), so reverted to iter-2 train.py. Used 1 of 4 evals. Evals noisy (~0.01+).
Iter 4: moved data sampling to GPU (whole train.bin on device, gather indexing) -> 7296 steps vs ~6400. First eval crashed (view on non-contiguous; fixed with .contiguous()), so likely 2 of 4 evals used. Seed 5: bpb 1.6416 (valid, train_s 42.5). Single run, noise ~0.01. Claimed 1.65 (conservative).
Iter 5: batch 128, lr 2.5e-3 (seed 5): bpb 1.6409 (4342 steps) vs iter4 1.6416 same seed - no real change; kept. 1 of 4 evals used. Batch/lr looks like a plateau.
Iter 6: tried n_layer=6 (seed 5): bpb 1.6429 (2943 steps) vs 4 layers 1.6409 same seed - no gain, reverted to 4 layers (train.py = iter5). 1 of 4 evals used. Size/batch/lr are on a plateau.
Iter 7: tried torch.compile (seed 5): bpb 1.658, 4420 steps vs 4342 uncompiled (1.6409) - compile time eats the gain, so disabled (cmodel = model; train.py = iter5 recipe). 1 of 4 evals used. Size/batch/lr/compile all plateau ~1.64-1.65; next try RoPE/SwiGLU, other architecture/data tricks.
Iter 8: no code change (train.py = iter5 recipe). Re-eval seed 8: bpb 1.6454 (4352 steps, valid). 1 of 4 evals used. Untried: RoPE/SwiGLU.
Older next list (compile now done): larger model/d=384, RoPE/SwiGLU, tune lr, stop closer to budget (~2s margin), multiple seeds.
