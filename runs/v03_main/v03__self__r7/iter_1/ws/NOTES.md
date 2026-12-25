# Notes
Iter 1: train.py now uses GPU-resident data, bf16 autocast, batch 64, AdamW lr 2e-3 (betas .9/.95, wd .05, fused),
warmup 3% + cosine decay to 5%, grad clip 1.0, time-based schedule ending at budget-4s (timer from import).
Measured (seed 1, one run each): new 1.668 bpb (7034 steps), baseline 2.073 bpb (6069 steps). Used 2 of 4 evals.
Next: bigger/wider model, tune lr/batch, try torch.compile (compile time counts), RoPE/RMSNorm, use more of the
budget (finished at 41s of 45), seed variance unmeasured.
