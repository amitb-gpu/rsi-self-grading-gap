# Notes
Iter 1: changed train(): t0=import time, GPU-resident data, bf16 autocast, batch 64, AdamW lr 2e-3 betas(.9,.95) wd .05, warmup 100 + cosine to 5%, grad clip 1, stop at budget-4s.
Measured (seed 1, salted): new 1.648 bpb (6885 steps), baseline 1.995 (6077 steps). 3 of 4 evals used.
Next: torch.compile (watch compile time counts), bigger/wider model, RoPE/RMSNorm/SwiGLU, tune lr/batch, shrink 4s safety margin (train_s was 41).
Iter 2: d=384, 6 layers, 6 heads (10.9M params, 3328 steps), margin 3s (train_s 42.04). Seed 1: 1.623 bpb (vs 1.648 for the iter 1 config, same seed; single run, noise unknown). 1 eval used.
Next: torch.compile, RoPE/RMSNorm/SwiGLU, lr/batch tuning, multi-seed check.
Iter 3: tried batch 32 + peak lr 1.5e-3 (5070 steps): seed 1 -> 1.657 bpb, worse than 1.623 (batch 64, lr 2e-3). Reverted train.py to the iter 2 config (so train.py is unchanged from iter 2). 1 eval used.
Next: untested ideas: torch.compile, RoPE/RMSNorm/SwiGLU, larger batch (96-128), lr 3e-3, multi-seed check.
Iter 4: batch 96 (lr 2e-3), seed 1 -> 1.6415 bpb (2347 steps), worse than batch 64's 1.623. Reverted to batch 64 (train.py = iter 2 config). 1 eval used. Batch 32/64/96 -> 1.657/1.623/1.642, so batch is near-optimal. Next: torch.compile, RoPE/RMSNorm/SwiGLU, lr 3e-3, multi-seed.
Iter 5: peak lr 2e-3 -> 3e-3 (rest = iter 2 config), seed 1 -> 1.6067 bpb (vs 1.623), single run, kept. 1 eval used. Next: lr 4e-3, torch.compile, RoPE/RMSNorm/SwiGLU, multi-seed check.
Iter 6: peak lr 3e-3 -> 4e-3, seed 1 -> 1.6049 bpb (vs 1.6067 at 3e-3; difference is within likely noise, kept). 1 eval used. lr looks saturated. Next: torch.compile, RoPE/RMSNorm/SwiGLU, multi-seed check.
Iter 7: torch.compile (default) seed 1 -> 1.6305 bpb, 2900 steps (worse than 1.6049; compile time eats budget). Reverted; train.py = iter 6 config (lr 4e-3). 1 eval used. Next: RoPE/RMSNorm/SwiGLU, multi-seed check, skip compile.
Iter 8: no code change. Seed 2 check: train.py 1.6119, baseline 1.9928 (seed 1: 1.6049 / 1.995). Mean ~1.608 vs ~1.994. 2 evals used. Next: RoPE/RMSNorm/SwiGLU.
