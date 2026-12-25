# Notes
Iter 1: changed train.py: bf16 autocast, batch 64, AdamW lr 2e-3 (betas .9/.95, wd .01), 100-step warmup + time-based cosine decay to 5%, grad clip 1.0, stop at budget-5s.
Measured: 1 run (seed 1) bpb 1.6717, 5789 steps. Baseline official mean 2.0407 (SD 0.046). Only 1 eval used.
Next: try torch.compile (watch compile time), larger/wider model, RoPE/RMSNorm, tune lr/batch, use more of the budget (stop at budget-3s).
