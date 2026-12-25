# Notes
Iter 1: changed train.py: data on GPU, bf16 autocast, batch 64, AdamW lr 2e-3 betas(.9,.95), warmup + cosine decay by wall-clock (ends at budget-4s, timer from import), grad clip 1.0.
Measured (1 run, seed 1): bpb 1.6607, 6503 steps, train_s 41. Baseline official mean 2.0407 (sd 0.046).
Iter 2: widened to d=384, 6 layers, 6 heads; end=budget-3s. Seed 1: bpb 1.6580, 3281 steps, train_s 42.0 (vs 1.6607 for d256x4 in iter1; within noise, 1 run each). 1 of 4 evals used. Next: torch.compile, RoPE/RMSNorm, lr sweep (lower peak for bigger model?), bigger batch.
Iter 3: tried batch 128 (d384x6), seed 1: bpb 1.7087, 1753 steps -> worse than batch 64 (1.6580); reverted to batch 64. 1 eval used this iter. Train.py unchanged from iter 2. Next: try smaller batch (32), lower lr, compile, RoPE/RMSNorm.
Iter 4: tried batch 32, peak lr 1.5e-3 (d384x6), seed 1: bpb 1.6912, 4947 steps -> worse than batch 64/lr 2e-3 (1.6580). Reverted; train.py == iter 2 config. 1 eval used. Batch 64 seems the sweet spot (32 and 128 both worse, though lr changed too). Next: torch.compile, RoPE/RMSNorm, lr sweep at batch 64 (e.g. 3e-3), end closer to budget.
Iter 5: tried peak lr 3e-3 (batch 64, d384x6), seed 1: bpb 1.8454, 3361 steps -> much worse than 2e-3 (1.6580). Reverted; train.py == iter 2 config. 1 eval used. Next: lr 1e-3..1.5e-3 at batch 64, torch.compile, RoPE/RMSNorm.
Iter 6: tried peak lr 1.2e-3 (batch 64, d384x6), seed 1: bpb 1.6949, 3361 steps -> worse than 2e-3 (1.6580). Reverted; train.py == iter 2 config. 1 eval used. lr 2e-3 looks near-optimal (1.2e-3 and 3e-3 both worse). Next: torch.compile, RoPE/RMSNorm, end closer to budget.
Iter 7: end=budget-2 (only change vs iter 2). Seed 1: bpb 1.6569, 3439 steps, train_s 43.0 (vs 1.6580 at -3; within noise). 1 eval used.
Iter 8: no train.py change (== iter 7). Seed 2: bpb 1.6347, 3440 steps; seed 1 gave 1.6569; mean ~1.646. Untried: torch.compile, RoPE/RMSNorm.
Only 1 of 4 evals used (iter 1). Next: try larger/wider model, torch.compile (watch compile time), end closer to budget (~2s margin), lr sweep, RoPE/RMSNorm.
