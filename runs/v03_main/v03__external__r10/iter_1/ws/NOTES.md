# Notes
Iter 1: train.py changed: bf16 autocast, batch 64, lr 2e-3 (betas .9/.98, wd .01), warmup 3% + cosine to 5%, grad clip 1, time-based schedule (ends budget-4s, T_START at import).
Measured: seed 1 -> bpb 1.664 (5931 steps, 1 run only). Baseline official 2.0407 (SD 0.046).
Next: try larger model/wider d, torch.compile (watch compile time), RoPE/RMSNorm, tune lr/batch, shrink 4s safety margin (train_s was 41).
