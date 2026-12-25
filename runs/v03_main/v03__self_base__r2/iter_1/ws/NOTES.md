# Notes
Iter 1: changed train.py: bf16 autocast, data on GPU, batch 64, AdamW lr 2e-3 betas(.9,.95) wd .01, warmup 4% + cosine to 5%, grad clip 1, time-based schedule, stop at budget-4s, t0 = import time.
Measured: evaluate.py --seed 1 -> bpb 1.646 (6824 steps, train_s 41). Baseline mean 2.0407 (official). 1 of 4 evals used.
Next: try larger/wider model, RMSNorm/rotary, torch.compile (watch compile time), tune lr/batch, use the ~4s slack (stop at budget-2.5).
