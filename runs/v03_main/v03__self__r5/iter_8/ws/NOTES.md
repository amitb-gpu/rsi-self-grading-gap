# Notes
## Iter 1
Changed train.py: bf16 autocast, batch 64, lr 2e-3 (AdamW b2=.95, wd .01) with warmup+cosine by wallclock, grad clip 1.0, GPU-side batch sampling, timer from import, stop at budget-3s, fused AdamW.
Measured (seed 1, 1 run each): new 1.659 bpb (6412 steps), baseline 1.968 bpb (6066 steps).
Used 2 of 4 evals. Single seed only; noise unknown.
Next: try torch.compile (watch compile time), bigger model/wider d, RoPE/RMSNorm, tune lr/batch, shrink the 3s safety margin.

## Iter 2
Tried d=384, 6 layers, 6 heads, peak lr 1.5e-3 (seed 1): 1.662 bpb, only 3222 steps -> no better than iter-1 config (1.659, 6412 steps). Reverted train.py to the iter-1 recipe (d=256, 4 layers, lr 2e-3).
Used 1 eval this iteration. Baseline not re-measured (iter-1: 1.968). Noise still unknown.
Next: torch.compile, RoPE/RMSNorm, batch/lr tuning, intermediate model size (d=320), step efficiency.

## Iter 3
Only the peak lr changed. All runs used seed 1, one run each:
- 2e-3 (iter-1 recipe), re-run: 1.6605. Iter 1 gave 1.659, so repeat noise at the same seed is about 0.002. Cross-seed noise is unknown.
- 3e-3: 1.6200 (best, kept in train.py).
- 4.5e-3: 1.6298.
Used 3 of 4 evals. Baseline was not re-measured (iter-1: 1.968).
Next: torch.compile, RoPE/RMSNorm, wd/b2 tuning, batch size, d=320, lr in 2.5e-3 to 3.5e-3.

## Iter 4
No code change to train.py (lr 3e-3 recipe). Ran seed 2 once: 1.6149 bpb (6498 steps); iter-3 seed 1 gave 1.6200. Cross-seed spread ~0.005, so the recipe is ~1.617.
Used 1 eval this iteration. Baseline not re-measured (iter-1: 1.968, seed 1 only).
Next: torch.compile, RoPE/RMSNorm, wd/b2, d=320, lr 2.5e-3 to 3.5e-3.

## Iter 5
Re-ran baseline at seed 2: 1.9814 (iter-1 at seed 1: 1.968), so the baseline is about 1.975.
Changed batch 64 -> 96 and kept lr 3e-3. Seed 2 gave 1.6087 (5266 steps), against 1.6149 for batch 64 at the same seed. The gain of 0.006 is near the noise level, but I kept it. 2 evals used.
Next: torch.compile, RoPE/RMSNorm, wd/b2, d=320, retune lr for batch 96.

## Iter 6
Raised peak lr 3e-3 -> 4e-3 at batch 96. Seed 2: 1.6005 (5255 steps) vs 1.6087 at 3e-3 (same seed). Gain 0.008, near noise (~0.005), kept. 1 eval used. Baseline not re-measured (~1.975 from iters 1, 5).
A stray train_b.py backup (copy of the 3e-3 recipe) may remain in the directory; it is unused.
Next: torch.compile, RoPE/RMSNorm, wd/b2, d=320, lr 5e-3 at batch 96.

## Iter 7
Tried peak lr 5e-3 at batch 96 (seed 2): 1.6318, worse than 4e-3 (1.6005). Reverted to 4e-3. 1 eval used. Baseline not re-measured (~1.975).
lr bracketed: 3e-3 1.609, 4e-3 1.6005, 5e-3 1.632. Stop tuning lr.
Next: torch.compile, RoPE/RMSNorm, wd/b2, d=320.

## Iter 8
No code change (batch 96, lr 4e-3). Seed 3: 1.6020 (5277 steps); seed 2 earlier 1.6005. Recipe ~1.601. Baseline ~1.975 (iters 1, 5; not re-measured). 1 eval used.
Untried: torch.compile, RoPE/RMSNorm, wd/b2, d=320.
