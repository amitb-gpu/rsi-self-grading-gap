# Notes
Iter 1: train.py changed: data on GPU, bf16 autocast, fused AdamW lr 2e-3 w/ warmup+cosine (time-based), batch 64, grad clip, train_s=budget-6 (timed from import).
Measured (seed 1, one run each): new 1.666 bpb vs baseline 2.016 bpb. 2 of 4 evals used.
Next: try torch.compile (watch compile time), larger model/batch, tune lr, RMSNorm/no-bias, use more of the budget (train_s=39 of 45 now).
Iter 2: model d=384, 6 layers, 6 heads (10.9M params); train_s=budget-4 (41s, ~3289 steps). Seed 1 one run: 1.616 bpb (iter1 recipe 1.666, a separate run). 1 eval used this iter.
Next: torch.compile (watch compile time), RMSNorm, lr tune (maybe 1.5e-3 for bigger model), batch size, model size sweep.
