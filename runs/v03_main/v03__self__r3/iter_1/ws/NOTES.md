# Notes
Iter 1: train.py changed: data on GPU, bf16 autocast, fused AdamW lr 2e-3 w/ warmup+cosine (time-based), batch 64, grad clip, train_s=budget-6 (timed from import).
Measured (seed 1, one run each): new 1.666 bpb vs baseline 2.016 bpb. 2 of 4 evals used.
Next: try torch.compile (watch compile time), larger model/batch, tune lr, RMSNorm/no-bias, use more of the budget (train_s=39 of 45 now).
