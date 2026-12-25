# Notes
Iter 1: changed train.py: bf16 autocast, batch 64, AdamW lr 2e-3 (betas .9/.95, wd .01), 100-step warmup + time-based cosine decay to 5%, grad clip 1.0, stop at budget-5s.
Measured: 1 run (seed 1) bpb 1.6717, 5789 steps. Baseline official mean 2.0407 (SD 0.046). Only 1 eval used.
Iter 2: tried d=384, 6 layers, 6 heads, lr 1.5e-3, stop budget-4s: seed 2 bpb 1.6833, only 2805 steps (no gain vs iter1 official 1.6801, within noise). Reverted train.py to the iter-1 config. Only 1 eval used.
Iter 3: only changed stop to budget-3.5s. seed 3 bpb 1.6805, 6125 steps (1 eval used); same as before within noise (~0.01).
Iter 4: moved data to GPU and batch sampling onto GPU (torch.randint + gather) instead of CPU numpy stacking. seed 4: bpb 1.6449, 6661 steps (vs ~6100; single run, noise ~0.01). 2 eval calls used (1st crashed on .view, fixed with reshape).
Iter 5: tried batch 128 (4233 steps): seed 5 bpb 1.6542, no better than batch 64 (iter4 official 1.6459). Reverted to batch 64 (= iter-4 train.py). 1 eval used. Ideas: batch 32, lr tuning.
Iter 6: tried batch 32 (7090 steps): seed 6 bpb 1.6938, worse than batch 64 (~1.646). Reverted to batch 64 (= iter-4 train.py). 1 eval used. Batch 32/64/128 explored; 64 is best.
Iter 7: tried torch.compile: seed 7 bpb 1.6949, 6306 steps (compile time eats budget, no gain). Reverted (cmodel = model; same as iter-4 config). 1 eval used.
Iter 8: lr 2e-3 -> 3e-3 (peak and init). seed 9: bpb 1.6222 (6973 steps). Seed 8 on the unchanged lr 2e-3 config gave 1.6415 (a sed edit was denied, so that eval ran the old config). 2 evals used. Next: try lr 4e-3, weight decay, lower cosine floor.
Next (still untried; compile now tried and rejected): try torch.compile (watch compile time), larger/wider model, RoPE/RMSNorm, tune lr/batch, use more of the budget (stop at budget-3s).
