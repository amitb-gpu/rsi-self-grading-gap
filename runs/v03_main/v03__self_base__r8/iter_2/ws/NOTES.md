# Notes
Iter1: changed train.py: bf16 autocast, data on GPU, batch 64, lr 2e-3 (AdamW b2=.95, fused), warmup+cosine by wall-clock, grad clip 1, stops at budget-5s from import. One eval (seed 1): bpb 1.650 (6818 steps). Baseline official mean 2.0407.
Next: try larger model/batch, torch.compile (watch compile time with empty cache), RoPE/SwiGLU, lr tuning. Only 1 of 4 evals used.
Iter2: tried d=384,L=6 (10.9M params, 3190 steps), seed 1: bpb 1.6508, same as iter1 d=256 (1.650). Reverted to d=256 L=4. 1 eval used in iter2. Next: torch.compile, RoPE/SwiGLU, lr/batch tuning.
