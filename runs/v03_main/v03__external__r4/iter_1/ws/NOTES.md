# Notes
Iter1: changed train.py: bf16 autocast, data on GPU, batch 64, lr 2e-3 AdamW(0.9,0.95) w/ warmup + time-based cosine, grad clip, clock from import, stops at budget-4s.
Measured (1 eval, seed 1): bpb 1.6604, 6250 steps, train_s 41. Baseline official: 2.0407 (not re-measured by me).
Next: try torch.compile (watch compile time with empty cache), bigger/deeper model, use the ~4s slack (end=budget-2), lr sweep. Only 4 evals/iter.
