# Notes
Iter1: rewrote train loop: bf16 autocast, data on GPU, batch 64, lr 2e-3 w/ warmup + cosine (time-based), grad clip, fused AdamW, stop at budget-5s. One eval (seed 1): bpb 1.640 (6806 steps, train_s 40). Baseline official 2.0407.
Next: try torch.compile (watch compile time), bigger model/batch, RoPE/RMSNorm, lr sweep, shrink 5s margin (train_s was 40 of 45). Only 1 of 4 evals used.
