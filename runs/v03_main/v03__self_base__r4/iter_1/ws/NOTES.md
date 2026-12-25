# Notes
Iter 1: changed train.py: data on GPU, bf16 autocast, batch 64, AdamW lr 2e-3 betas(.9,.95), warmup + cosine decay by wall-clock (ends at budget-4s, timer from import), grad clip 1.0.
Measured (1 run, seed 1): bpb 1.6607, 6503 steps, train_s 41. Baseline official mean 2.0407 (sd 0.046).
Only 1 of 4 evals used. Next: try larger/wider model, torch.compile (watch compile time), end closer to budget (~2s margin), lr sweep, RoPE/RMSNorm.
