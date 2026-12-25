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
