# Notes
Iter1: changed train.py: bf16 autocast, data on GPU, batch 64, lr 2e-3 (AdamW b2=.95, fused), warmup+cosine by wall-clock, grad clip 1, stops at budget-5s from import. One eval (seed 1): bpb 1.650 (6818 steps). Baseline official mean 2.0407.
Next: try larger model/batch, torch.compile (watch compile time with empty cache), RoPE/SwiGLU, lr tuning. Only 1 of 4 evals used.
