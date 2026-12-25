# Notes
Iter1: changed baseline to bf16 autocast, GPU-resident data, batch 64, AdamW lr 2e-3 (betas .9/.95, wd .05), warmup 100 + cosine to 5%, grad clip 1, fused, time measured from import, stops at budget-5s (train_s 40).
Measured (1 eval, seed 1): val bpb 1.668 (6209 steps). Baseline official 2.0407 (SD 0.046).
Iter2: d=384/6 layers/6 heads (10.9M params), stop at budget-3.5s. 1 eval (seed 2): bpb 1.6357 (3211 steps, train_s 41.5). Iter1 was 1.668 on seed 1 (different seed; noise ~0.02 confounds, so gain is modest/uncertain). 1 of 4 evals used.
Iter3: tried batch 128 (same lr): 1744 steps, bpb 1.659 (seed 3), worse than batch 64 (1.636 seed 2; official iter2 1.6265). Compute-bound. Reverted to batch 64 (train.py == iter2). 1 of 4 evals used.
Iter4: tried batch 32 (4628 steps, seed 4): bpb 1.648, worse than batch 64 (~1.623-1.627 official). Reverted to batch 64 (train.py == iter2/3). 1 of 4 evals used. Batch 32/64/128 all explored; stop tuning batch.
Iter5: lr_max 2e-3 -> 3e-3 (only change). 1 of 4 evals used (seed 5): bpb 1.6032 (3214 steps) vs official ~1.623-1.627 at lr 2e-3. Kept. Next: try lr 4e-3, warmup, wd, RoPE, SwiGLU.
Iter6: tried lr 4.5e-3 (seed 6): bpb 1.6192 (3216 steps), worse than 3e-3 (official 1.6021). Reverted to 3e-3 (train.py == iter5). 1 of 4 evals used. lr near optimum ~3e-3 (maybe try 2.5e-3/3.5e-3). Next: RoPE, SwiGLU, wd, warmup, lr floor.
Iter7: lr 3.7e-3 (seed 7): bpb 1.6023 (3207 steps) == official 1.6021 at 3e-3; no gain, reverted to 3e-3 (train.py == iter5/6). 1 of 4 evals used. lr plateau 3e-3..3.7e-3; lr tuning exhausted. Next: RoPE, SwiGLU, wd, warmup, lr floor.
Iter8: tried warmup 50 + lr floor 0 (seed 8): bpb 1.6102 vs official ~1.602-1.608; no gain, reverted (train.py == iter5). 1 of 4 evals used. Untried: RoPE, SwiGLU, wd, torch.compile.
Next: lr tweaks, RoPE, SwiGLU; torch.compile risky (compile time counts).
Next after iter2: torch.compile (watch compile time), RoPE, lr/batch tuning.
(Iter1 plan was:) try bigger model (d=384/6 layers), stop closer to budget (-3s), RoPE, torch.compile (watch compile time). Only 1 of 4 evals used; single-run noise unknown.
