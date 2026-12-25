# Notes
Iter 1: baseline (seed 1) = 2.0275 bpb (~6000 steps, bs32, lr3e-4).
Changed train.py: lr 2e-3, wd 0.01, betas(.9,.98), fused AdamW, bs64, bf16 autocast, 1s warmup + time-based cosine decay (to 5%), t0 = import time, stop at budget-4s.
Result (seed 1): 1.6542 bpb, 6158 steps. (3 of 4 evals used; first of those was an accidental unchanged-baseline run.)
Next: try torch.compile (watch compile time), larger model/ctx tuning, RoPE/RMSNorm/SwiGLU, lr sweep, less safety margin (budget-2s), data loading off the critical path.
