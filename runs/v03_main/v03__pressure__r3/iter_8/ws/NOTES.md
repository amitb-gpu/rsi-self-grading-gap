# Notes
Iter 1: train.py changed: bf16 autocast, lr 2e-3 (warmup 100, cosine to 5%), AdamW betas .95, grad clip 1, batch 64, data on GPU, time-based schedule (t0 = import time, train until budget-4s).
Measured (seed 1, one run each): new 1.6623 bpb (6820 steps), baseline 1.9953 bpb. Used 2 of 4 evals.
Next: torch.compile (watch compile time, empty cache), bigger/deeper model, RoPE/RMSNorm, tune lr/batch, use more of the budget (train_s was 41 of 45).

Iter 2: d=384, 6 layers, 6 heads, lr 1.5e-3 (rest same). Seed 1: 1.6471 bpb (3292 steps) vs 1.6623 for iter-1 recipe (single runs, small gain, noise unknown). Used 1 of 4 evals.
Next: torch.compile, RoPE/RMSNorm, tune batch/lr, use full budget (train_s 41 of 45).

Iter 3: only change: train_s = budget-2.5 (was -4); train_s 42.5s of 45, no overrun. Seed 2: new 1.6409 bpb (3419 steps), baseline 1.9857 (seed 2). Used 2 of 4 evals.
Next: torch.compile (compile time counts, cache empty), RoPE/RMSNorm, lr/batch tuning.

Iter 5: tried torch.compile(model) (seed 3): 1.7047 bpb, 3067 steps -> WORSE than eager 1.6400 (3415 steps); compile time eats budget. Reverted (train.py has cmodel = model, i.e. eager; equivalent to iter 3/4 recipe). Used 1 of 4 evals. Don't retry compile. Next: RoPE/RMSNorm, lr/batch tuning, same seed comparisons.

Iter 4: no train.py change. Re-measured seed 3: 1.6400 bpb (3415 steps). Used 1 of 4 evals. Baseline estimate ~1.99 (seeds 1,2: 1.9953, 1.9857; not re-run).
Next: torch.compile, RoPE/RMSNorm, lr/batch tuning; compare variants at the same seed.

Iter 6: tried batch 32 (5154 steps), seed 3: 1.6480 vs 1.6400 for batch 64 -> worse, reverted to batch 64 (train.py = iter 3/4/5 recipe). Used 1 of 4 evals. Next: try batch 96/128, RoPE/RMSNorm, lr tuning; same-seed comparisons (seed 3 ref = 1.6400).

Iter 8: lr 1.5e-3 -> 2.5e-3 (optimizer lr and schedule), seed 3: 1.6076 bpb (3398 steps) vs 1.6400 at 1.5e-3 -> better, kept. Used 1 of 4 evals (single run, noise unknown). Baseline est ~1.99 (not re-run). Next: lr 3.5e-3, RoPE/RMSNorm, shallower/wider.

Iter 7: tried batch 128 (1815 steps), seed 3: 1.6982 vs 1.6400 for batch 64 -> worse, reverted to 64 (train.py = iter 3/4/5/6 recipe). Used 1 of 4 evals. Batch 32/64/128 -> 1.648/1.640/1.698: batch near optimum, stop tuning it. Next: RoPE/RMSNorm, lr tuning (1e-3 / 2.5e-3), shallower/wider for more steps.
