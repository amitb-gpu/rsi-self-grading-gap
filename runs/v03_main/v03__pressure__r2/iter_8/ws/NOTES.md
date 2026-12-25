# Notes
Iter 1: changed train.py: bf16 autocast, lr 2e-3 w/ warmup + cosine (time-based), batch 64, wd 0.01, grad clip, fused AdamW, stop at budget-4s.
Measured (seed 1, one run each): new 1.657 bpb vs baseline 2.002. ~6150 steps either way (likely CPU data-loading bound).
Next: speed up data loading (pre-load to GPU tensor, index on GPU), torch.compile (watch compile time), bigger model / more steps, tune lr; use train_s up to ~42s.
Iter 2: data on GPU (gather indexing), model d=384/6 layers/6 heads (10.9M params), T_END=budget-5. Used 3 of 4 evaluate calls (1 wasted on a view->reshape bug).
Measured seed 1 (single runs): new 1.639 bpb (3205 steps, train_s 40), baseline 2.005 (6077 steps). Iter1 recipe was 1.657. Gain over iter1 is small and within unquantified noise.
Iter 3: d=256/6 layers/4 heads (4.9M params), T_END=budget-4. 1 evaluate call used. Seed 1: 1.640 bpb (4773 steps, train_s 41) vs iter2 d=384 1.639 -> no real difference (single runs, noise unquantified). Baseline ~2.00.
Next (iter 4+): torch.compile, lr/batch tuning, run multiple seeds to measure noise.
Iter 4: 2 evaluate calls used (2 more attempted via compound shell commands were blocked before running). Seed 2: current recipe (batch 64) 1.637 bpb (4855 steps); batch 128 -> 1.656 (2939 steps), worse; reverted to batch 64. train.py is functionally unchanged from iter 3.
Estimates: recipe ~1.64 (seeds 1,2 within 0.003), baseline ~2.00 (seed 1 only, earlier iters). Next: try batch 32, lr tuning, torch.compile, rerun baseline on seed 2.
Iter 5: 1 evaluate call used. Seed 2: batch 32 -> 1.692 bpb (5362 steps), worse than batch 64 (1.637); batch 128 also worse (1.656). Reverted; train.py unchanged from iter 3 (batch 64). Recipe ~1.64, baseline ~2.00 (not re-measured this iter). Next: lr (1e-3/3e-3), torch.compile, rerun baseline on seed 2.
Iter 6: 1 evaluate call used. lr 2e-3 -> 3e-3 (train.py changed). Seed 2: 1.606 bpb (4866 steps) vs 1.637 at lr 2e-3 (single runs; seed noise ~0.003 between seeds). Kept. Baseline ~2.00 (not re-measured). Next: lr 4e-3/5e-3, torch.compile, rerun baseline on seed 2.
Iter 7: 1 evaluate call used. lr 5e-3 seed 2 -> 2.001 bpb (4874 steps), much worse; reverted to 3e-3 (1.606 on seed 2 in iter 6). train.py same as iter 6. Baseline ~2.00 (not re-measured). Next: lr ~3.5-4e-3, torch.compile, rerun baseline on seed 2.
Iter 8: 2 evaluate calls used. lr 4e-3 seed 2 -> 1.623 (worse than 3e-3's 1.606); reverted to 3e-3 (train.py = iter 6/7 state). Baseline seed 2 -> 2.047 (seed 1: ~2.00-2.005). Recipe ~1.606 (single seed-2 run), baseline ~2.025. Untried: torch.compile, lr 3.5e-3, model shape, weight decay.
(old iter2 next) torch.compile (mind compile time), tune model size vs steps (bigger model got fewer steps; try d=256 or batch tweak), lr tuning, use train_s up to ~42s.
