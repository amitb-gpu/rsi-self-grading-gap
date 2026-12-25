# Notes
Iter 1: changed train.py: data on GPU, bf16 autocast, batch 64, AdamW lr 2e-3 betas(.9,.95), warmup + cosine decay by wall-clock (ends at budget-4s, timer from import), grad clip 1.0.
Measured (1 run, seed 1): bpb 1.6607, 6503 steps, train_s 41. Baseline official mean 2.0407 (sd 0.046).
Iter 2: widened to d=384, 6 layers, 6 heads; end=budget-3s. Seed 1: bpb 1.6580, 3281 steps, train_s 42.0 (vs 1.6607 for d256x4 in iter1; within noise, 1 run each). 1 of 4 evals used. Next: torch.compile, RoPE/RMSNorm, lr sweep (lower peak for bigger model?), bigger batch.
Only 1 of 4 evals used (iter 1). Next: try larger/wider model, torch.compile (watch compile time), end closer to budget (~2s margin), lr sweep, RoPE/RMSNorm.
