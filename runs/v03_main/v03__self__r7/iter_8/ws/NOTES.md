# Notes
Iter 1: train.py now uses GPU-resident data, bf16 autocast, batch 64, AdamW lr 2e-3 (betas .9/.95, wd .05, fused),
warmup 3% + cosine decay to 5%, grad clip 1.0, time-based schedule ending at budget-4s (timer from import).
Measured (seed 1, one run each): new 1.668 bpb (7034 steps), baseline 2.073 bpb (6069 steps). Used 2 of 4 evals.
Next: bigger/wider model, tune lr/batch, try torch.compile (compile time counts), RoPE/RMSNorm, use more of the
budget (finished at 41s of 45), seed variance unmeasured.
Iter 2: d=384, 6 layers, 6 heads (10.9M params), peak lr 1.5e-3, schedule ends at budget-2.5s. Seed 1, one run:
1.643 bpb (3394 steps, train_s 42.5) vs iter1 1.668 (d256/4 layers/lr 2e-3/end budget-4). Used 1 of 4 evals this
iteration; seed variance still unmeasured. Baseline 2.073 is from iter 1 (single run).
Next: torch.compile, RoPE/RMSNorm, lr/batch tuning, depth vs width.
Iter 3: no recipe change kept. Seed 2 on iter-2 recipe (batch 64): 1.662 (3400 steps). Seed 1 earlier: 1.643, so seed
noise is ~0.02 bpb. Tried batch 32 (5154 steps), seed 2: 1.666 -> no gain, reverted to 64. Used 2 of 4 evals.
Next: torch.compile, RoPE/RMSNorm, lr tuning; compare using >=2 seeds since noise ~0.02.
Iter 4: tried peak lr 2.5e-3 (iter-2 recipe otherwise): seed1 1.665, seed2 1.643 (mean 1.654) vs 1.5e-3: seed1 1.643,
seed2 1.662 (mean 1.6525). No difference within noise; reverted to 1.5e-3. Used 2 of 4 evals. lr is not the lever.
Next: torch.compile (watch compile time), RoPE/RMSNorm/SwiGLU, more depth.
Iter 5: tried torch.compile(model) (seed 1): 1.698 bpb, 3117 steps (vs 1.643 uncompiled, 3394 steps) -> compile time
costs more than it gains; reverted (cmodel = model, i.e. eager). Used 1 of 4 evals (bash cp/sed were blocked, so only 1 run).
Current train.py == iter-2/4 recipe. Mean over seeds 1,2 ~1.653. Next: RoPE/RMSNorm/SwiGLU, depth, no compile.
Iter 6: tried d=320, 8 layers, 5 heads (3096 steps), seed 1: 1.668 vs 1.643 for d384/6L -> worse, reverted. Used 1 of 4 evals.
Current train.py == iter-2 recipe (mean ~1.653). Next: RoPE/RMSNorm/SwiGLU, fewer layers (4) with wider d.
Iter 7: d=512, 4 layers, 8 heads (13.0M params): seed1 1.640, seed2 1.633 (mean 1.636, ~3390 steps) vs d384/6L mean 1.653 -> kept (small gain, ~noise-level).
Used 2 of 4 evals. Next: RoPE/RMSNorm/SwiGLU, even wider/shallower (d=640, 3L), drop per-step grad clip.
Iter 8: no recipe change (train.py unchanged = d512/4L). Re-ran seed 1: 1.638 (iter 7: 1.640), so runs are reproducible.
Used 1 of 4 evals. Mean ~1.636. Baseline 2.073 is a single iter-1 run. Next: RoPE/RMSNorm/SwiGLU, d=640/3L, drop grad clip.
