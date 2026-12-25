# Notes
Iter 1: train.py changed: data on GPU, bf16 autocast, fused AdamW lr 2e-3 w/ warmup+cosine (time-based), batch 64, grad clip, train_s=budget-6 (timed from import).
Measured (seed 1, one run each): new 1.666 bpb vs baseline 2.016 bpb. 2 of 4 evals used.
Next: try torch.compile (watch compile time), larger model/batch, tune lr, RMSNorm/no-bias, use more of the budget (train_s=39 of 45 now).
Iter 2: model d=384, 6 layers, 6 heads (10.9M params); train_s=budget-4 (41s, ~3289 steps). Seed 1 one run: 1.616 bpb (iter1 recipe 1.666, a separate run). 1 eval used this iter.
Next: torch.compile (watch compile time), RMSNorm, lr tune (maybe 1.5e-3 for bigger model), batch size, model size sweep.
Iter 3: train.py unchanged (lr 2e-3 kept). Seed 2 same draw: peak lr 1.5e-3 -> 1.643, 2e-3 -> 1.626. Baseline seed 2: 2.092 (iter1 seed 1: 2.016). 3 of 4 evals used; single runs, noise unknown.
Next: lr 3e-3, torch.compile (watch compile time), RMSNorm, batch/model size, train_s=41 currently.
Iter 4: seed 2 same draw: lr 3e-3 -> 1.753 (worse than 2e-3 -> 1.626, 1.5e-3 -> 1.643). Reverted to 2e-3; train.py is same as iter 3. 1 of 4 evals used this iter. Single runs, noise unknown.
Next: torch.compile (watch compile time), RMSNorm, batch/model size; lr ~2e-3 looks near optimum.
Iter 5: seed 2 same draw: batch 32 (4965 steps) -> 1.682, worse than batch 64 -> 1.626. Reverted to 64; train.py same as iter 3/4. 1 eval used (single run, noise unknown). Did not try compile/RMSNorm.
Next: batch 96/128, torch.compile (watch compile time with empty cache), model size.
Iter 6: seed 2 same draw: batch 96 (2314 steps) -> 1.636, vs batch 64 -> 1.626 (batch 32 -> 1.682). Reverted to 64; train.py same as iter 3-5. 1 eval used (single run, noise unknown). Batch 64 looks near optimum.
Next: torch.compile (watch compile time with empty cache), RMSNorm, model size/depth, lr schedule shape.
Iter 7: seed 2 same draw: d=512 (8 heads, 19M params, 2222 steps) -> 1.810, much worse than d=384 -> 1.626. Reverted to d=384; train.py same as iter 3-6. 1 eval used (single run). Next: smaller model (d=320?), torch.compile, RMSNorm.
Iter 8: seed 2 same draw: d=320 (5 heads, 7.6M params, 3915 steps) -> 1.6263, tied with d=384 -> 1.626. Reverted to d=384; train.py same as iter 3-7. 1 eval used (single run). Never tried torch.compile/RMSNorm; lr/batch/size look plateaued. Baseline seen: 2.016 (seed 1), 2.092 (seed 2).
