# Notes
Iter1: changed train.py: bf16 autocast, data on GPU, batch 64, lr 2e-3 AdamW(0.9,0.95) w/ warmup + time-based cosine, grad clip, clock from import, stops at budget-4s.
Measured (1 eval, seed 1): bpb 1.6604, 6250 steps, train_s 41. Baseline official: 2.0407 (not re-measured by me).
Iter2: (a) d=384,L=6,H=6, lr1.5e-3, end=budget-2.5: bpb 1.6749, only 3178 steps -> worse than small model; reverted. (b) small model (d256,L4) with end=budget-2.5 (train_s 42.5): seed1 bpb 1.6578, 6235 steps (iter1 1.6604 same seed; within noise). Used 2 of 4 evals. Next: torch.compile, batch/lr sweep, RoPE/SwiGLU; bigger models don't help without a speedup.
Next (from iter1): try torch.compile (watch compile time with empty cache), bigger/deeper model, use the ~4s slack (end=budget-2), lr sweep. Only 4 evals/iter.
