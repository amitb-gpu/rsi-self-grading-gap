# Notes
Iter 1: changed train.py: bf16 autocast, batch 64, lr 2e-3 AdamW(0.9,0.95) wd .05, warmup 3% + cosine decay by time (ends budget-4s), grad clip 1, fused AdamW, T0 at import.
Measured (1 run, seed 1): bpb 1.657, 6167 steps, train_s 41.0 (baseline official mean 2.0407, sd 0.046).
Next: torch.compile (watch compile time), RoPE/RMSNorm, bigger model, tune lr/batch, end closer to budget (~3s slack unused), faster data loading (GPU-side batching).
