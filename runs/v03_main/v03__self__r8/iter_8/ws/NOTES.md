# Notes
Iter 1: baseline (seed 1) = 2.0275 bpb (~6000 steps, bs32, lr3e-4).
Changed train.py: lr 2e-3, wd 0.01, betas(.9,.98), fused AdamW, bs64, bf16 autocast, 1s warmup + time-based cosine decay (to 5%), t0 = import time, stop at budget-4s.
Result (seed 1): 1.6542 bpb, 6158 steps. (3 of 4 evals used; first of those was an accidental unchanged-baseline run.)
Iter 2: moved training data to GPU (GPU-side random batch gather), margin budget-3s. Seed 1: 1.6318 bpb, 7294 steps (iter1: 1.6542, 6158 steps). 2 of 4 evals used (1 wasted on a .view bug, fixed with .contiguous()). Baseline estimate still 2.0275. Not yet tried: torch.compile, RoPE/RMSNorm/SwiGLU, lr sweep, larger model.
Iter 3: tried d=384, 6 layers, 6 heads (10.9M params): 1.6330 bpb, 3323 steps (seed 1) vs 1.6318 for d=256/4L -> no gain, reverted. 1 of 4 evals used. train.py == iter 2 version (est 1.632). Next: torch.compile, RoPE/RMSNorm/SwiGLU, lr sweep (3e-3?), d=256 with 6 layers, budget-2s margin.
Iter 4: base_lr 2e-3 -> 3e-3 (only change). Seed 1: 1.5976 bpb, 7364 steps (vs 1.6318). 1 of 4 evals used. Next: lr 4e-3/5e-3, torch.compile, RoPE/RMSNorm/SwiGLU, budget-2s margin (train_s was 42.0).
Iter 5: lr sweep, seed 1: 5e-3 -> 1.6324, 4e-3 -> 1.6171, (iter4) 3e-3 -> 1.5976. 3e-3 best; reverted to 3e-3 (train.py == iter 4). 2 of 4 evals used. Try lr 2.5e-3, torch.compile, RoPE/RMSNorm/SwiGLU, budget-2s margin. Single-seed comparisons; noise unknown.
Iter 6: batch 64->128 (lr 3e-3): 1.6131 bpb, 4375 steps (worse than 1.5976 / 7364 steps; GPU compute-bound, not launch-bound). Reverted to bs64 (train.py == iter 4). 1 of 4 evals used. Try bs32, lr 2.5e-3, torch.compile, RoPE/RMSNorm/SwiGLU, budget-2s margin.
Iter 7: lr 2.5e-3 -> 1.6152 (worse than 3e-3 1.5976, seed 1, 7258 steps). Reverted to 3e-3 (train.py == iter 4). 1 of 4 evals used. lr optimum ~3e-3. Next: torch.compile, RoPE/RMSNorm/SwiGLU, bs32, budget-2s margin.
Iter 8: bs32 (lr 3e-3): 1.6531, 7841 steps (worse than bs64 1.5976). Reverted to bs64 (train.py == iter 4). 1 of 4 evals used. bs optimum ~64. Untried: torch.compile, RoPE/RMSNorm/SwiGLU, budget-2s margin, depth 6 at d256.
Next (from iter 1): try torch.compile (watch compile time), larger model/ctx tuning, RoPE/RMSNorm/SwiGLU, lr sweep, less safety margin (budget-2s), data loading off the critical path.
