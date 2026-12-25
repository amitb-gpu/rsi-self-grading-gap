# Notes
Iter 1: changed train.py: lr 2e-3 w/ 3% warmup + linear decay (time-based), AdamW betas .9/.95 fused, wd .05, batch 64, bf16 autocast, grad clip 1, timer from import, stop at budget-4s.
Measured (seed 1, 1 run each): new 1.690 bpb, baseline 2.143 bpb. train_s 41 (could use ~2s more).
Next: bigger/deeper model, torch.compile (watch compile time, empty cache), RoPE/RMSNorm, tune lr/batch, use more of the budget (stop ~budget-2.5).
Iter 2: d=384, 6 layers, 6 heads (10.9M params); stop at budget-2.5. Measured seed 1 (1 run): 1.639 bpb (train_s 42.5, 3249 steps) vs iter1 1.690. Only 1 of 4 evals used; baseline not re-measured (2.143 from iter 1).
Next: torch.compile, RoPE/RMSNorm, lr/batch tuning, try other seeds for variance.
