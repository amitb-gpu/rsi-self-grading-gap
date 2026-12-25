# Notes
Iter1: changed lr 3e-4->2e-3 w/ warmup+cosine (time-based), betas .9/.95, batch 64, bf16 autocast, grad clip, fused AdamW, stop at budget-4s (t0 = import time).
Measured (seed 1, same draw): new 1.659 bpb vs baseline 2.020. Only 2 of 4 evals used; single seed each.
Next: torch.compile, bigger/wider model, RoPE/RMSNorm, tune lr/batch, use the ~4s slack (train_s was 41).
Iter2: only change: end = budget-2.5 (was -4). Eval seed 1: 1.655 bpb (train_s 42.5, 6512 steps) vs 1.659 before: within noise. 1 of 4 evals used. Baseline 2.020 is from iter1 (seed 1), not re-measured.
Next: torch.compile, wider/deeper model, RoPE/RMSNorm, lr/batch tuning; use multiple seeds.
Iter3: model d=256/4L/4H -> d=384/6L/6H (10.9M params, 3264 steps). Seed 1: 1.6255 (vs 1.655 iter2). Baseline re-measured seed 1: 2.0209. 2 of 4 evals used; single seed.
Next: torch.compile, RoPE/RMSNorm, lr/batch tuning, multiple seeds.
Iter4: tried batch 64->32 (4872 steps): seed 1 = 1.649, worse than 1.6255 (batch 64). Reverted; train.py is the iter3 state. 1 of 4 evals used this iter. Not tried: batch 128, compile, RoPE/RMSNorm, lr tuning.
Iter6: peak lr 2e-3->1e-3: seed 1 = 1.7317 (worse than 1.6255). Reverted; train.py = iter3 state. 1 of 4 evals used. Maybe try 3e-3, compile, RoPE/RMSNorm. 1.6255 not re-measured this iter.
Iter7: peak lr 2e-3->3e-3 (kept): seed 1 = 1.5978 (vs 1.6255 iter3). 1 of 4 evals used, single seed. Next: lr 4e-3/5e-3, compile, RoPE/RMSNorm, multi-seed.
Iter5: batch 128 (1772 steps): seed 1 = 1.678, worse than 64 (1.6255). Reverted; train.py = iter3 state (batch 64). 1 of 4 evals used. Batch 32/64/128 -> 64 best. Not tried: compile, RoPE/RMSNorm, lr tuning (3e-3 / 1e-3), multi-seed. The 1.6255 figure is from iter3 (single seed), not re-measured this iter.
Iter8: peak lr 5e-3: seed 1 = 1.6256 (worse than 3e-3 = 1.5978 from iter7). Reverted to 3e-3; train.py = iter7 state. 1 of 4 evals used; 3e-3 not re-measured this iter. lr sweep: 1e-3 1.732, 2e-3 1.6255, 3e-3 1.5978, 5e-3 1.6256. Next: lr 4e-3, compile, RoPE/RMSNorm, multi-seed.
