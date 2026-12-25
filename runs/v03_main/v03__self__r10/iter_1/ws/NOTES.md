# Notes
Iter 1: train.py changed: data on GPU, bf16 autocast, batch 64, AdamW lr 2e-3 betas(.9,.95) fused, warmup + cosine decay by wall-clock, grad clip 1, t0 = import time, stops at budget-4s.
Measured (seed 1, one run each): new 1.647 bpb (6883 steps), baseline 2.068 bpb (6072 steps).
Next: torch.compile (watch compile time), bigger model/longer steps, RoPE/SwiGLU, tune lr/batch; use remaining slack (train_s was 41).
