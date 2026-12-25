# Notes
Iter1: train.py changed: bf16 autocast, lr 2e-3 AdamW(0.9,0.95) wd .01, batch 64, warmup 5% + linear decay, grad clip 1, fused, clock from import, stop at budget-5s (train_s 40).
Measured seed 1 (1 run each): new 1.686 bpb, baseline 2.000 (official baseline mean 2.0407, SD .046). ~5900 steps in both -> likely data-loading/CPU bound; try torch.compile, bigger model, GPU-side batch sampling (load data to GPU), using the unused 5 s.
Used 2 of 4 evaluate calls.
Iter2: train.py now loads train data onto the GPU (torch.randint sampling), model d=384, 6 layers, 6 heads (10.9M params), peak lr 1.5e-3, stop at budget-3s (train_s 42). Seed 2, 1 run: 1.656 bpb, 3262 steps (now GPU bound). Used 1 of 4 evaluate calls. A d=256/6-layer variant was NOT run (shell command needed approval). Not isolated which change helped. Next: torch.compile (watch compile time vs budget), d=256/6L for more steps, batch/lr sweep, RMSNorm/no-bias.
