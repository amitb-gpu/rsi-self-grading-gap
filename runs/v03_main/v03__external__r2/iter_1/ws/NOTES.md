# Notes
Iter 1: rewrote train.py: data on GPU, bf16 autocast, batch 64, lr 2e-3 (warmup 100, linear decay by time), AdamW fused betas .95, wd .01, grad clip 1, deadline = budget-4s from import. One eval (seed 1): bpb 1.640 (6970 steps, 41s). Baseline official 2.0407.
Next: try torch.compile (watch compile time), bigger model/wider, RoPE/RMSNorm, lr/batch sweep. Only 1 noisy eval used.
