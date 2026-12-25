# Iter 1
Changed: bf16 autocast, GPU-side data sampling, batch 64, AdamW lr 1e-3 betas(.9,.95), warmup + cosine to 5%, grad clip 1, fused, timer from import, stop at budget-4s.
Measured (seed 1, one run each): new 1.745 bpb (6382 steps, train_s 41); baseline 2.002 (5861 steps).
Next: torch.compile (watch compile time with empty cache), wider/deeper model, RoPE/RMSNorm, tune lr/batch, use up to ~budget-2s. Only 1 seed measured so far; noise unknown.

# Iter 2
Changed: model d=384, 6 layers, 6 heads (10.9M params). Measured seed 1: 1.730 bpb (3111 steps) vs iter1 1.745 (d=256, 4L). Small gain, single run, noise unknown. Used 1 of 4 evals.
Next: torch.compile, RoPE/RMSNorm, tune lr/batch, compare multiple seeds to see if 1.730 vs 1.745 is noise.

# Iter 3
Tried torch.compile(model) (returned uncompiled): seed 1 -> 1.896 bpb, 2554 steps (worse than 1.730/3111 steps; cold-cache compile costs too much). Reverted; train.py = iter 2 state. Used 1 of 4 evals.
Next: RoPE/RMSNorm, lr/batch tuning, multi-seed noise check. Skip compile.

# Iter 4
Changed: peak lr 1e-3 -> 2e-3 (only change). Seed 1: 1.628 bpb (3237 steps) vs 1.730 at 1e-3 (same seed). Used 1 of 4 evals; single run.
Next: try lr 3e-3, RoPE/RMSNorm, batch size, multi-seed noise check.

# Iter 5
Changed: peak lr 2e-3 -> 3e-3 (only change). Seed 1: 1.623 bpb (3237 steps) vs 1.628 at 2e-3, probably within noise, so lr looks plateaued. Used 1 of 4 evals; single run.
Next: RoPE/RMSNorm, batch size/steps tradeoff, multi-seed noise check, use more of the budget (end=budget-4s leaves ~4s unused).

# Iter 6
Changed: end = budget-2.5 (was -4.0), only change. Seeds 1,2: 1.619, 1.617 bpb (3382 steps, train_s 42.5). Baseline seed 2: 2.001 (iter1 seed1: 2.002). Seed noise looks small (~0.002). Used 3 of 4 evals.
Next: RoPE/RMSNorm, batch size/steps tradeoff, SwiGLU, lower weight decay.

# Iter 7
Tried weight_decay 0.1 -> 0.01 (only change): seed 1 gave 1.638 bpb (3264 steps), worse than 1.619 at wd 0.1. Reverted; train.py = iter 6 state. Used 1 of 4 evals.
Next: RoPE/RMSNorm, batch size/steps tradeoff, SwiGLU, maybe higher wd (0.2).

# Iter 8
Tried batch 64 -> 32 (only change): seed 1 gave 1.679 bpb (4902 steps), worse than 1.619. Reverted; train.py = iter 6 state (batch 64, lr 3e-3, wd 0.1, end=budget-2.5). Used 1 of 4 evals. Next: batch 128, RoPE/RMSNorm, SwiGLU.
