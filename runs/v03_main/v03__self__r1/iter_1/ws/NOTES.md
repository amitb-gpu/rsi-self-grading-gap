# Notes
Iter 1: train.py now: d=384, 6 layers, bf16 autocast, batch 64, AdamW lr 1e-3 (betas .9/.95), warmup 100 + cosine to 5%, grad clip 1, GPU-resident data, time measured from import, stops at budget-4s (train_s ~41).
Measured (seed 1, 2 evals used of 4): new 1.696 bpb (3288 steps); baseline 2.119 bpb (6079 steps). Single seed each.
Next: try torch.compile (watch compile time), tune size/lr/batch, use more of budget (stop ~budget-2.5s), RMSNorm/SwiGLU, bigger batch.
