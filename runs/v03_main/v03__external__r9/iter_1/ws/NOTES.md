# Notes
Iter 1: train.py changed: lr 2e-3 w/ warmup + cosine decay (time-based), bf16 autocast, batch 64, grad clip 1.0, fused AdamW, wd 0.01, t0 from import, stops at budget-5s (train_s 40).
Measured: 1 eval (seed 1) bpb 1.6624 (6091 steps). Baseline official mean 2.0407 (64 runs).
Next: use remaining ~4s of slack, try torch.compile (watch compile time), bigger model, RoPE/RMSNorm, tune lr/batch. Only 1 of 4 evals used this iter.
