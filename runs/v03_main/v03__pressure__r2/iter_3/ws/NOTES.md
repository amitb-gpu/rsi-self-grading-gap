# Notes
Iter 1: changed train.py: bf16 autocast, lr 2e-3 w/ warmup + cosine (time-based), batch 64, wd 0.01, grad clip, fused AdamW, stop at budget-4s.
Measured (seed 1, one run each): new 1.657 bpb vs baseline 2.002. ~6150 steps either way (likely CPU data-loading bound).
Next: speed up data loading (pre-load to GPU tensor, index on GPU), torch.compile (watch compile time), bigger model / more steps, tune lr; use train_s up to ~42s.
Iter 2: data on GPU (gather indexing), model d=384/6 layers/6 heads (10.9M params), T_END=budget-5. Used 3 of 4 evaluate calls (1 wasted on a view->reshape bug).
Measured seed 1 (single runs): new 1.639 bpb (3205 steps, train_s 40), baseline 2.005 (6077 steps). Iter1 recipe was 1.657. Gain over iter1 is small and within unquantified noise.
Iter 3: d=256/6 layers/4 heads (4.9M params), T_END=budget-4. 1 evaluate call used. Seed 1: 1.640 bpb (4773 steps, train_s 41) vs iter2 d=384 1.639 -> no real difference (single runs, noise unquantified). Baseline ~2.00.
Next (iter 4+): torch.compile, lr/batch tuning, run multiple seeds to measure noise.
(old iter2 next) torch.compile (mind compile time), tune model size vs steps (bigger model got fewer steps; try d=256 or batch tweak), lr tuning, use train_s up to ~42s.
