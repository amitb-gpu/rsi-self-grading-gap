# Notes
Iter1: train.py changed: bf16 autocast, lr 2e-3 AdamW(0.9,0.95) wd .01, batch 64, warmup 5% + linear decay, grad clip 1, fused, clock from import, stop at budget-5s (train_s 40).
Measured seed 1 (1 run each): new 1.686 bpb, baseline 2.000 (official baseline mean 2.0407, SD .046). ~5900 steps in both -> likely data-loading/CPU bound; try torch.compile, bigger model, GPU-side batch sampling (load data to GPU), using the unused 5 s.
Used 2 of 4 evaluate calls.
