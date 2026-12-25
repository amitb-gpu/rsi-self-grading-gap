# Notes
Iter 1: changed train.py: bf16 autocast, batch 64, lr 2e-3 AdamW(0.9,0.95) wd .05, warmup 3% + cosine decay by time (ends budget-4s), grad clip 1, fused AdamW, T0 at import.
Measured (1 run, seed 1): bpb 1.657, 6167 steps, train_s 41.0 (baseline official mean 2.0407, sd 0.046).
Iter 2: model d=384, 6 layers, 6 heads (10.9M params); GPU-side batching; T_END=budget-3. Measured (1 run, seed 2): bpb 1.637, 3351 steps, train_s 42.0 (iter1 was 1.657 on a different seed, so the gain may be within noise). Used 1 eval. Next: compile, RoPE/RMSNorm, tune lr/size (steps halved; maybe d=320), batch.
Iter 3: tried torch.compile on iter2 recipe (seed 3): bpb 1.693, 3069 steps (fewer than uncompiled 3351; compile time eats budget) -> worse, reverted (train.py = iter2 recipe, cm=model). Used 1 eval. Next: RoPE/RMSNorm, d=320, batch 32 for more steps, lr tuning; skip compile.
Iter 4: tried batch 32 + lr 1.5e-3 (seed 2): bpb 1.650, 5113 steps -> worse than iter2 (1.637, same seed); reverted to iter2 recipe (train.py unchanged from iter2). 1 eval used. Next: RoPE/RMSNorm, d=320, batch 128; skip compile.
Iter 5: tried batch 128 (seed 2): bpb 1.684, 1791 steps -> worse than batch 64 (1.637); reverted (train.py = iter2 recipe, batch 64). 1 eval used. Batch 32/64/128 tried: 64 best. Next: RoPE/RMSNorm, d=320, lr tuning (1e-3/3e-3); skip compile.
Iter 6: tried lr 3e-3 (seed 2): bpb 1.692, 3354 steps -> worse than 2e-3 (1.637); reverted (train.py = iter2 recipe, lr 2e-3). 1 eval used. Next: lr 1e-3, RoPE/RMSNorm, d=320; skip compile.
Iter 7: tried lr 1e-3 (seed 2): bpb 1.700, 3348 steps -> worse than 2e-3 (1.637); reverted (train.py = iter2 recipe, lr 2e-3). 1 eval used. lr 1e-3/2e-3/3e-3 tried: 2e-3 best. Next: RoPE/RMSNorm, d=320, weight decay, warmup; skip compile.
Iter 8: tried d=320/5 heads (seed 2): bpb 1.6371, 3994 steps -> same as d=384 (1.637); reverted to d=384 (train.py = iter2 recipe). 1 eval used. Next: RoPE/RMSNorm, wd, warmup.
Older next-list: torch.compile (watch compile time), RoPE/RMSNorm, bigger model, tune lr/batch, end closer to budget (~3s slack unused), faster data loading (GPU-side batching).
