# Notes
Iter 1: train.py changes: bf16 autocast, lr 2e-3 AdamW(0.9,0.95) fused, batch 64, warmup+cosine schedule on time, timer starts at import, stop at budget-3s.
Measured (seed 1, 1 run each): new 1.657 bpb (6454 steps); baseline 1.998 bpb (6091 steps).
Next: steps are probably data-loader/CPU bound; preload data to GPU, bigger model/batch, RoPE, tune lr. 2 of 4 evals used.
