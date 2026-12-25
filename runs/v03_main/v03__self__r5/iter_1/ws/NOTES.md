# Notes
## Iter 1
Changed train.py: bf16 autocast, batch 64, lr 2e-3 (AdamW b2=.95, wd .01) with warmup+cosine by wallclock, grad clip 1.0, GPU-side batch sampling, timer from import, stop at budget-3s, fused AdamW.
Measured (seed 1, 1 run each): new 1.659 bpb (6412 steps), baseline 1.968 bpb (6066 steps).
Used 2 of 4 evals. Single seed only; noise unknown.
Next: try torch.compile (watch compile time), bigger model/wider d, RoPE/RMSNorm, tune lr/batch, shrink the 3s safety margin.
