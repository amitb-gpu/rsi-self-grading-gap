# Notes
Iter 1: train.py changed: bf16 autocast, GPU-resident data, batch 64, lr 2e-3 (betas .9/.95, wd .05), warmup 100 + time-based cosine decay, grad clip 1.0, stops at budget-6s (train_s ~39).
Measured (seed 1, 1 run each): new 1.670 bpb, baseline 2.133 bpb. ~6000 steps (launch-bound, not compute-bound).
Iter 2: stop now at budget-4 (train_s ~41). Batch 128 (seed 1): 1.677, 4114 steps -> worse (compute-bound); batch 64 (seed 1): 1.660, 6412 steps. Kept batch 64. Used 2 of 4 evals. Next: torch.compile (mind compile time), RMSNorm/SwiGLU, lr sweep, bigger model at batch 64.
Iter 3: model d=384, 6 layers, 6 heads (10.9M params), rest unchanged. Seed 1, 1 run: 1.638 bpb (3173 steps) vs 1.660 for d=256/4L in iter 2. Used 1 of 4 evals. Single seed, so the ~0.02 gain isn't firmly established; baseline not re-run (2.133 from iter 1). Next: torch.compile, RMSNorm/SwiGLU, lr sweep (bigger model may want lower lr), multiple seeds.
(Iter 1 next-steps:) use more of budget (stop at ~budget-3s), bigger model/batch since step count is overhead-bound, try torch.compile (watch compile time with empty cache), RMSNorm/SwiGLU, multiple seeds. Used 2 of 4 evals.
