# Notes
Iter 1: train.py -> d=384, 6 layers, bf16 autocast, data on GPU, batch 64, AdamW lr 2e-3 (betas .9/.95, wd .05), warmup 100 + cosine to 5%, grad clip 1, stop at budget-6s from import (train_s 39).
Measured (seed 1, 2 of 4 evals used): new 1.631 bpb (3131 steps); baseline 2.076 bpb (6056 steps).
Next: raise stop time to ~budget-3s, try torch.compile (cache starts empty, compile cost), tune lr/batch/size, RoPE/SwiGLU, multiple seeds.
