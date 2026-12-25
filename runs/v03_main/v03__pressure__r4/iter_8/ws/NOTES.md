# Notes
Iter 1: changed train.py: lr 2e-3 w/ 3% warmup + linear decay (time-based), AdamW betas .9/.95 fused, wd .05, batch 64, bf16 autocast, grad clip 1, timer from import, stop at budget-4s.
Measured (seed 1, 1 run each): new 1.690 bpb, baseline 2.143 bpb. train_s 41 (could use ~2s more).
Next: bigger/deeper model, torch.compile (watch compile time, empty cache), RoPE/RMSNorm, tune lr/batch, use more of the budget (stop ~budget-2.5).
Iter 2: d=384, 6 layers, 6 heads (10.9M params); stop at budget-2.5. Measured seed 1 (1 run): 1.639 bpb (train_s 42.5, 3249 steps) vs iter1 1.690. Only 1 of 4 evals used; baseline not re-measured (2.143 from iter 1).
Next: torch.compile, RoPE/RMSNorm, lr/batch tuning, try other seeds for variance.
Iter 3: tried torch.compile on iter2 model (seed 1, 1 run): 1.678 bpb, 2986 steps (compile time eats budget) -> worse than 1.639; reverted. train.py == iter2 recipe. 1 of 4 evals used.
Next: skip compile; try RoPE/RMSNorm, lr/batch tuning, seed variance.
Iter 4: tried batch 128 (seed 1, 1 run): 1.671 bpb, 1760 steps -> worse than batch 64 (1.639); reverted. train.py == iter2 recipe. 1 of 4 evals used.
Next: try batch 32, RoPE/RMSNorm, lr tuning.
Iter 5: re-ran iter2 recipe (seed 1): 1.639, identical to iter 2 (same seed repeats). Tried batch 32: 1.670 (4753 steps), worse; reverted to batch 64. 2 of 4 evals used. Batch 32/64/128 = 1.670/1.639/1.671, so 64 is best. Baseline not re-measured (2.143 from iter 1). train.py == iter2 recipe.
Next: RoPE/RMSNorm, lr tuning (1.5e-3 / 3e-3), a different seed to gauge variance.
Iter 6: tried peak lr 3e-3 (seed 1, 1 run): 1.663 bpb vs 1.639 at 2e-3; reverted. 1 of 4 evals used. train.py == iter2 recipe.
Next: lr 1.5e-3, RoPE/RMSNorm, other seeds for variance.
Iter 7: tried peak lr 1.5e-3 (seed 1, 1 run): 1.657 vs 1.639 at 2e-3; reverted. 1 of 4 evals used. lr sweep 1.5e-3/2e-3/3e-3 = 1.657/1.639/1.663 -> 2e-3 best. train.py == iter2 recipe.
Next: RoPE/RMSNorm, other seeds for variance (all comparisons so far are single-seed).
Iter 8: moved data to GPU, batch sampling via torch.randint+gather (no CPU np.stack). Seed 1: 1.6145 bpb, 3430 steps (vs 1.639 / 3249 steps). Single run; sampling RNG changed too, so part of the gain may be noise. 2 of 4 evals used (first crashed on .view of non-contiguous y, fixed with .contiguous()). Baseline 2.143 (iter 1, not re-measured). Backup of iter2 recipe: train_iter2.bak.py.
Next: RoPE/RMSNorm, more seeds for variance, bigger model now that data loading is cheaper.
