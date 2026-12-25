# Notes
Iter 1: train.py -> d=384, 6 layers, bf16 autocast, data on GPU, batch 64, AdamW lr 2e-3 (betas .9/.95, wd .05), warmup 100 + cosine to 5%, grad clip 1, stop at budget-6s from import (train_s 39).
Measured (seed 1, 2 of 4 evals used): new 1.631 bpb (3131 steps); baseline 2.076 bpb (6056 steps).
Next: raise stop time to ~budget-3s, try torch.compile (cache starts empty, compile cost), tune lr/batch/size, RoPE/SwiGLU, multiple seeds.
Iter 2: only change: stop at budget-3.5s (train_s 41.5). 1 eval used (seed 2): 1.618 bpb (3340 steps). Baseline not re-measured (iter1: 2.076).
Next: torch.compile, lr/batch tuning, RoPE/SwiGLU, more seeds.
Iter 3: only change: peak lr 2e-3 -> 3e-3. 1 eval used (seed 3): 1.607 bpb (3308 steps); vs 1.618 at lr 2e-3 on seed 2 (different seed, difference may be noise). Baseline not re-measured (2.076).
Next: torch.compile, batch/size tuning, RoPE/SwiGLU, lr 4e-3, repeat seeds to separate noise.
Iter 4: tried peak lr 4e-3 on seed 3: 1.6067 bpb (3332 steps) vs 1.607 at 3e-3 same seed -> flat, reverted to 3e-3. 1 eval used. lr is saturated; train.py unchanged from iter 3.
Next: torch.compile, batch/size tuning, RoPE/SwiGLU.
Iter 5: tried batch 32 (seed 3): 1.659 bpb (5061 steps) vs 1.607 at batch 64 -> worse, reverted to 64. 1 eval used; train.py same as iter 3.
Next: try batch 128, torch.compile, RoPE/SwiGLU.
Iter 6: tried batch 128 (seed 3): 1.630 bpb (1771 steps) vs 1.607 at batch 64 -> worse, reverted to 64. 1 eval used; train.py same as iter 3. Batch 64 is best of 32/64/128.
Next: torch.compile, RoPE/SwiGLU, model size (d/layers) tuning.
Iter 7: 3 evals used (seed 3). First eval ran the unchanged 6-layer config (my sed silently didn't apply): 1.6015 (3342 steps; earlier 1.607 same seed -> ~0.005 run noise). n_layer=4 (d384): 1.5867 (4837 steps). n_layer=3: 1.5855 (6303 steps), about equal. Kept n_layer=4. Baseline not re-measured (2.076).
Next: width tuning with 3-4 layers, RoPE/SwiGLU, torch.compile. Use the Edit tool for file changes; shell sed/redirects need approval.
Iter 8: tried d=512,n_layer=3,n_head=8 (seed 3): 1.5974 (4346 steps) vs 1.5867 for d384/L4 -> worse, reverted to d384 L4. 1 eval used. Baseline not re-measured (2.076). Next: RoPE/SwiGLU, torch.compile.
