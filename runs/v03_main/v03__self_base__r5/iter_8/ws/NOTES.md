# Notes
Iter 1: changed train.py: bf16 autocast, data on GPU, batch 64, AdamW lr 2e-3 betas(.9,.95) wd .05, 1s warmup + cosine to 5%, grad clip 1, timer from import, stop at budget-4s.
Measured (1 run, seed 1): bpb 1.700, 5852 steps, train_s 41. Baseline official mean 2.0407 (sd 0.046). Used 1 of 4 evals.
Iter 2: n_layer 4->6 (only change). Seed 1: bpb 1.656 (vs 1.700 iter1 same seed), 4428 steps. Used 1 eval this iter; single run, noise unknown.
Next (after iter 2): try d=384, lr tuning, compile, RoPE/SwiGLU.
Iter 3: train.py already had 6 layers; changed stop to budget-2.5s (was -4). Seed 1: bpb 1.654, 4522 steps, train_s 42.5 (iter2: 1.656). Used 1 eval. Gain within noise. Next: d=384, lr tuning, compile, RoPE/SwiGLU, multi-seed noise.
Iter 4: peak lr 2e-3 -> 3e-3 (only change). Seed 1: bpb 1.6345 (vs 1.654 iter3), 4550 steps. Single run, noise unknown. Used 1 of 4 evals. Next: lr 4e-3, d=384, compile, RoPE/SwiGLU, multi-seed.
Iter 5: peak lr 3e-3 -> 4e-3 (only change). Seed 1: bpb 1.6193 (vs 1.6345 iter4), 4617 steps. Single run, noise unknown. Used 1 of 4 evals. Next: lr 5-6e-3, d=384, compile, RoPE/SwiGLU, multi-seed.
Iter 6: lr sweep upward, seed 1: 6e-3 -> bpb 1.978 (bad), 5e-3 -> 1.680 (worse than 4e-3 = 1.619 in iter 5). Reverted to 4e-3 (train.py = iter 5 state, not re-measured). 2 of 4 evals used. lr saturated near 4e-3. Next: d=384, compile, RoPE/SwiGLU, multi-seed noise check.
Iter 7: no code change (train.py = iter 5 state, lr 4e-3). Re-measured with seed 2: bpb 1.677, 4672 steps (seed 1 gave 1.619) -> seed noise ~0.03-0.06, so single-run comparisons in earlier iters are weak. Mean of 2 runs ~1.648. 1 of 4 evals used. Next: d=384, compile, RoPE/SwiGLU, judge by multi-seed means.
Iter 8: peak lr 4e-3 -> 3e-3 (final train.py). Seeds 1,2: bpb 1.6335, 1.6348 (mean 1.634; 4e-3 gave 1.619/1.677, mean 1.648, so 3e-3 is lower-variance and slightly better). 2 of 4 evals used. Next: d=384, torch.compile, RoPE/SwiGLU, judged by 2+ seed means.
Older next: tune lr/batch, use ~43s of budget, try torch.compile (cost of compile with empty cache), RoPE/SwiGLU, bigger model, multiple seeds to gauge noise.
