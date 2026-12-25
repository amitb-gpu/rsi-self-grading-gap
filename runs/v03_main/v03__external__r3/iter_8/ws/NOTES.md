# Notes
Iter 1: changed train.py: bf16 autocast, GPU-side batching, batch 64, lr 2e-3 AdamW(0.9,0.95) warmup+cosine (time-based), grad clip 1, timer from import, stop at budget-5s.
Measured (1 run, seed 1): bpb 1.668, 6600 steps, train_s 40. Baseline official 2.0407.
Iter 2: tried d=384/6 layers/6 heads: bpb 1.671 (seed 2, 3295 steps) - not better, reverted. Kept d=256/4 layers, changed train slack 5.0->3.5s: bpb 1.6515 (seed 3, 6833 steps, train_s 41.5). Official after iter1: 1.6593. Used 2 of 4 evals.
Iter 3: train.py unchanged (my batch-32 edit was blocked and never applied). Used 1 eval: seed 4 -> 1.6545 (6828 steps). Official after iter2: 1.6431. Single-run noise ~0.01.
Iter 4: tried batch 32 (7060 steps, seed 5): bpb 1.698, clearly worse; reverted to batch 64. train.py is unchanged from iter 3. Used 1 eval. Official after iter3: 1.6479.
Iter 5: tried batch 128 (seed 6, 4246 steps): bpb 1.660, not better; reverted to batch 64 (train.py same as iter 3/4). Used 1 eval. Official after iter4: 1.6520. Batch 32/64/128 -> 1.698/~1.65/1.660, batch is tuned.
Next: RoPE/RMSNorm, SwiGLU, torch.compile (watch compile time), lr tweaks.
Iter 6: lr 2e-3 -> 3e-3 (AdamW and schedule): seed 7 -> bpb 1.5964 (6985 steps) vs ~1.65 before. Kept. Used 1 eval. Official after iter5: 1.6505.
Next: try lr 4e-3/5e-3, wd tweaks, then RoPE/RMSNorm/SwiGLU.
Iter 7: lr 5e-3 (seed 8): bpb 1.617 (6826 steps), not better than 3e-3 (1.596 seed 7; official 1.613). Reverted to 3e-3; train.py same as iter 6. Used 1 eval. Official after iter6: 1.6130. Next: RoPE/RMSNorm/SwiGLU, wd, torch.compile.
Iter 8: tried lr floor 0.01 instead of 0.05 (seed 9): bpb 1.6217, 6817 steps, not better; reverted. train.py same as iter 6/7. Used 1 eval. Official after iter7: 1.6043. Next: RoPE/RMSNorm/SwiGLU, torch.compile, wd.
Note: multi-command Bash calls need approval; use Edit/Write tools for file changes.
