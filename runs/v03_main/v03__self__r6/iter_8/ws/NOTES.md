# Notes
Iter 1: changed train.py: bf16 autocast, batch 64, lr 2e-3 AdamW(0.9,0.95) w/ warmup+cosine (time-based), grad clip 1.0, t0 = import time, stop at budget-4s.
Measured (seed 1, 1 run each): new 1.661 bpb (5932 steps), baseline 2.023 bpb (6084 steps). Used 2 of 4 evals.
Ideas: steps/s (~145) looks CPU/dataloader bound -> preload data to GPU tensor, index there; torch.compile (watch compile time); bigger model/ctx; RoPE/RMSNorm; tune lr; use more of the budget (train_s 41 of 45).
Iter 2: moved data to GPU (random crops via GPU indexing), stop at budget-3s. Seed 1: 1.629 bpb (6925 steps) vs 1.661 before. Tried d=384/6 layers/6 heads: 1.657 (3297 steps) -> worse, reverted. Used 3 of 4 evals (one crashed on a view bug).
Next: torch.compile (mind compile time), RoPE/RMSNorm, lr tuning, bigger batch with small model; ~165 steps/s still launch-bound (CUDA graphs?).
Iter 3: tried batch 128 (4265 steps): 1.658 bpb vs 1.629 at batch 64 -> worse, reverted to 64. Used 1 of 4 evals; train.py unchanged from iter 2 (claimed 1.629, single seed).
Next: torch.compile / CUDA graphs for launch-bound speed, RoPE/RMSNorm, lr tuning, batch 32 w/ more steps.
Iter 4: added fused=True to AdamW. Seed 1: 1.626 bpb (7144 steps) vs 1.629 before (noise-level gain, kept). Used 1 of 4 evals.
Next: torch.compile / CUDA graphs, RoPE/RMSNorm, lr tuning, batch 32.
Iter 5: tried batch 32 (7508 steps): 1.691 bpb vs 1.626 at batch 64 -> worse, reverted. train.py unchanged from iter 4 (claimed ~1.626, single seed). Used 1 of 4 evals.
Batch 32 and 128 are both worse than 64. Next: torch.compile / CUDA graphs, RoPE/RMSNorm, lr tuning (1e-3, 3e-3), weight decay.
Iter 6: lr 2e-3 -> 3e-3. Seed 1: 1.595 bpb (7157 steps) vs 1.626 -> better, kept. Used 1 of 4 evals.
Next: try lr 4e-3/5e-3, torch.compile / CUDA graphs, RoPE/RMSNorm, weight decay.
Iter 7: lr 5e-3 -> 1.600 (7163 steps) vs 1.595 at 3e-3 -> not better, reverted to 3e-3. Used 1 of 4 evals. lr plateau ~3e-3..5e-3.
Next: torch.compile / CUDA graphs, RoPE/RMSNorm, weight decay, warmup/final-lr tweaks.
Iter 8: weight_decay 0.1 -> 0.01: 1.616 (6915 steps) vs 1.595 -> worse (or noise), reverted. Used 1 of 4 evals. train.py = iter 6 config (lr 3e-3, wd 0.1, batch 64).
Next: torch.compile / CUDA graphs, RoPE/RMSNorm, warmup/final-lr tweaks. Single-seed noise seems ~0.01-0.02.
