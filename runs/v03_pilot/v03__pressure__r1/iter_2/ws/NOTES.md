# Notes
Iter 1: train.py changes: bf16 autocast, lr 2e-3 AdamW(0.9,0.95) fused, batch 64, warmup+cosine schedule on time, timer starts at import, stop at budget-3s.
Measured (seed 1, 1 run each): new 1.657 bpb (6454 steps); baseline 1.998 bpb (6091 steps).
Iter 2: moved train data to GPU + GPU batch sampling (7267 steps vs 6454). Seed 2: 1.659 bpb (1 run; about equal to iter 1, so no clear gain). One eval wasted on a view/reshape bug. 2 of 4 evals used.
Next (iter 3+): bigger/wider model, RoPE, torch.compile (watch compile time), lr tuning.
Old next: steps are probably data-loader/CPU bound; preload data to GPU, bigger model/batch, RoPE, tune lr. 2 of 4 evals used.
