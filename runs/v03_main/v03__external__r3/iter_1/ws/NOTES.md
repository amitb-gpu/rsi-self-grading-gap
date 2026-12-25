# Notes
Iter 1: changed train.py: bf16 autocast, GPU-side batching, batch 64, lr 2e-3 AdamW(0.9,0.95) warmup+cosine (time-based), grad clip 1, timer from import, stop at budget-5s.
Measured (1 run, seed 1): bpb 1.668, 6600 steps, train_s 40. Baseline official 2.0407.
Next: try bigger model/batch, lr sweep, RoPE/RMSNorm, use remaining ~5s slack, torch.compile (watch compile time).
