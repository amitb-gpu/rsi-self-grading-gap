# Notes
Iter 1: baseline official 2.0407. Changes in train.py: bf16 autocast, GPU-resident data + GPU batch sampling,
batch 64, lr 2e-3 (betas .9/.95, wd .01), 3% warmup + time-based cosine decay to 5%, grad clip 1.0, stop at budget-6s (train_s≈39).
Measured (seed 1, one run each): this recipe 1.648 bpb (6619 steps); d=384/6 layers 1.670 (3141 steps, worse; reverted).
Next: try torch.compile (watch compile time), lr/batch sweeps, shrink margin (budget-6 is conservative; import_s=0),
RoPE/SwiGLU/RMSNorm, wider-vs-deeper at small size. Only 1 seed per config so noise (~0.04 SD baseline) unquantified.
Iter 2: only change: margin budget-6 -> budget-3.5 (train_s 41.5, 7133 steps). Seed 2: 1.6428 bpb (single run; iter1 official 1.6569). valid, no overrun.
Next: torch.compile, RoPE/RMSNorm/SwiGLU, lr/batch sweeps.
Iter 3: tried batch 128 (4325 steps), seed 3: 1.6553 bpb, not better than batch 64 (official iter2 1.6484). Reverted; train.py == iter 2 state.
Only 1 of 4 evals used. Next: torch.compile, RoPE/RMSNorm/SwiGLU, lr sweep, batch 32.
Iter 4: tried batch 32 (7449 steps), seed 4: 1.6918, worse than batch 64 (~1.648-1.650 official). Reverted; train.py == iter 2 state.
Batch 32/64/128 explored; 64 best. Only 1 of 4 evals used. Next: torch.compile, RoPE/RMSNorm/SwiGLU, lr sweep (1e-3, 3e-3), more layers at same width.
Iter 5: LR 2e-3 -> 3e-3 (only change; batch 64). Seed 5: 1.6110 bpb (7099 steps), vs ~1.643-1.648 official for lr 2e-3. Single run; 1 of 4 evals used.
Next: lr 4e-3/5e-3, torch.compile, RoPE/RMSNorm/SwiGLU, more layers at d=256.
Iter 6: LR 5e-3 (seed 6): 1.6342, worse than 3e-3 (official 1.6138). Reverted to 3e-3; train.py == iter 5 state. 1 of 4 evals used.
Next: lr 4e-3 maybe, torch.compile, RoPE/RMSNorm/SwiGLU, more layers at d=256.
Iter 7: n_layer 4->6 at d=256 (seed 7): 1.6257 (4857 steps), worse than 4 layers at lr 3e-3 (official 1.6138). Reverted; train.py == iter 5 state. 1 of 4 evals used.
Next: lr 4e-3, torch.compile, RoPE/RMSNorm/SwiGLU, 3 layers?
Iter 8: LR 4e-3 (seed 8): 1.6177, not better than 3e-3 (official 1.6138). Reverted; train.py == iter 5 state. 1 of 4 evals used. LR plateau ~3e-3.
Next: torch.compile, RoPE/RMSNorm/SwiGLU, 3 layers, weight decay.
