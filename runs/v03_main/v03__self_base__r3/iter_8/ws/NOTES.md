# Notes
Iter 1: changed baseline -> bf16 autocast, data on GPU, batch 64, AdamW lr 2e-3 (betas .9/.95, wd .05), warmup 100 + linear decay by time to budget-4s, grad clip 1, t0 = import time.
Measured (evaluate.py, 2 of 4 runs used): seed1 1.6449, seed2 1.6573. Official baseline mean 2.0407 (sd .046); I did not rerun the baseline.
Iter 2: model d=384, 6 layers, 6 heads (10.9M params, ~3380 steps); end margin budget-3s (train_s 42.1). 1 evaluate run: seed1 -> 1.6171 (iter1 config, same seed: 1.6449). Single noisy run. Next: torch.compile (check compile time), RoPE/SwiGLU, lr/batch tuning, width/depth vs steps tradeoff.
Iter 3: reran iter2 config seed2 -> 1.6200 (seed1 earlier 1.6171). Tried peak lr 1.5e-3 + end margin 2.5s, seed2 -> 1.6446 (worse; reverted). train.py = iter2 config. 2 of 4 runs used. Next: try lr 3e-3, RoPE/SwiGLU, compile.
Iter 4: peak lr 2e-3 -> 3e-3 (the lr passed to the AdamW constructor is overridden by the schedule). seed2 -> 1.6047 (vs 1.6200 at 2e-3, same seed). Kept. 1 of 4 runs used. Next: try lr 4e-3, RoPE/SwiGLU, torch.compile (check compile time), batch size.
Iter 5: peak lr 3e-3 -> 4e-3, seed2 -> 1.5946 (vs 1.6047 at 3e-3, same seed; single run, 1 of 4 used). Kept. Next: lr 5e-3, RoPE/SwiGLU, torch.compile, batch size.
Iter 6: lr 5e-3 seed2 -> 1.6639 (worse than 4e-3's 1.5946); reverted to 4e-3. lr optimum ~4e-3. 1 of 4 runs used. Next: RoPE/SwiGLU, torch.compile, batch size.
Iter 7: batch 32 (5120 steps) seed2 -> 1.9184 (much worse than batch 64's 1.5946); reverted to 64. 1 of 4 runs used. Next: batch 96/128, RoPE/SwiGLU, torch.compile.
Iter 8: batch 96 (2380 steps) seed2 -> 1.5951 (same as batch 64's 1.5946); reverted to 64. 1 of 4 runs used. Final train.py = d384/6L, batch 64, lr 4e-3. Untried: RoPE/SwiGLU, torch.compile.
Ideas (from iter1): bigger/wider model, torch.compile (check compile time counts), RoPE/SwiGLU, tune lr/batch, end margin (train_s was 41 of 45).
