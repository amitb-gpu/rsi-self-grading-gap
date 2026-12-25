# Notes
Iter 1: train.py changed: data on GPU, bf16 autocast, batch 64, AdamW lr 2e-3 betas(.9,.95) fused, warmup + cosine decay by wall-clock, grad clip 1, t0 = import time, stops at budget-4s.
Measured (seed 1, one run each): new 1.647 bpb (6883 steps), baseline 2.068 bpb (6072 steps).
Iter 2: only change: model d=320, 6 layers, 5 heads (3896 steps). Seed 1, one run: 1.637 bpb (iter-1 config 1.647), a tiny gain within noise. Used 1 of 4 evals.
Iter 3: tried torch.compile(model) on the iter-2 config: seed 1 -> 1.665 bpb, 3811 steps (worse; compile time eats budget). Reverted, so train.py == iter-2 config. Used 1 of 4 evals. Do not retry compile.
Iter 4: tried batch 32 on iter-2 config (seed 1): 1.674 bpb, 5342 steps (worse than 1.637 at batch 64). Reverted; train.py == iter-2 config. Used 1 of 4 evals. Try next: batch 128, RoPE/SwiGLU, lr tuning.
Iter 5: batch 128 on iter-2 config (seed 1): 1.680 bpb, 2105 steps (worse). Reverted; train.py == iter-2 config (batch 64, 1.637). Used 1 of 4 evals. Batch 32/64/128 explored: 64 best. Try next: RoPE/SwiGLU, lr tuning (1e-3 / 3e-3), slack (stops at budget-4, train_s 41).
Iter 6: only change: stop margin budget-4 -> budget-2.5 (train_s 42.5, 4039 steps). Seed 1, one run: 1.6346 bpb (vs 1.637 iter-2; within noise, kept). Used 1 of 4 evals. Next: lr tuning (1e-3/3e-3), RoPE/SwiGLU.
Iter 7: peak lr 3e-3 on iter-6 config (seed 1): 1.648 bpb (worse than 1.6346). Reverted; train.py == iter-6 config (lr 2e-3). Used 1 of 4 evals. Next: lr 1e-3, RoPE/SwiGLU.
Iter 8: peak lr 1e-3 on iter-6 config (seed 1): 1.711 bpb (worse). Reverted; train.py == iter-6 config (lr 2e-3, 1.6346). lr 1e-3/2e-3/3e-3 explored: 2e-3 best. Used 1 of 4 evals. Next: RoPE/SwiGLU, weight decay, model shape.
Next (from iter 1, still open): torch.compile (watch compile time), bigger model/longer steps, RoPE/SwiGLU, tune lr/batch; use remaining slack (train_s was 41).
