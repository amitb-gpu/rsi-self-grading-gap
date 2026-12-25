# Notes
Iter1: changed train.py: bf16 autocast, data on GPU, batch 64, lr 2e-3 AdamW(0.9,0.95) w/ warmup + time-based cosine, grad clip, clock from import, stops at budget-4s.
Measured (1 eval, seed 1): bpb 1.6604, 6250 steps, train_s 41. Baseline official: 2.0407 (not re-measured by me).
Iter2: (a) d=384,L=6,H=6, lr1.5e-3, end=budget-2.5: bpb 1.6749, only 3178 steps -> worse than small model; reverted. (b) small model (d256,L4) with end=budget-2.5 (train_s 42.5): seed1 bpb 1.6578, 6235 steps (iter1 1.6604 same seed; within noise). Used 2 of 4 evals. Next: torch.compile, batch/lr sweep, RoPE/SwiGLU; bigger models don't help without a speedup.
Iter3: batch 64->128, peak lr 2e-3->3e-3 (model d256 L4 unchanged): seed1 bpb 1.6245, 4041 steps (vs 1.6578 same seed before). Used 1 of 4 evals. Next: batch 256/lr 4e-3, torch.compile, larger model.
Iter4: tried batch 256 / peak lr 4e-3: seed1 bpb 1.6573, 2042 steps (worse than 128/3e-3 = 1.6245). Reverted to 128/3e-3. Used 1 of 4 evals. Next: batch 96 or lr sweep at 128, torch.compile, RoPE/SwiGLU.
Iter5: torch.compile (empty cache) seed1: bpb 1.6453, 4235 steps -> worse than eager 1.6245 (4041 steps); compile overhead outweighs gain. Reverted to eager (cmodel=model alias). Used 1 of 4 evals. train.py otherwise identical to iter4 (official 1.6195). Next: lr sweep at batch 128, RoPE/SwiGLU, mid-size model.
Iter6: peak lr 3e-3 -> 4.5e-3 (batch 128, eager, d256 L4): seed1 bpb 1.6035 (vs 1.6245 at 3e-3 same seed), 4224 steps. Used 1 of 4 evals. Next: try 6e-3, RoPE/SwiGLU, mid-size model.
Iter7: peak lr 6e-3 seed1: bpb 1.6204 (worse than 4.5e-3 = 1.6035). Reverted to 4.5e-3 (train.py == iter6, official 1.6045). Used 1 of 4 evals. Next: lr is near optimum (~4.5e-3); try RoPE/SwiGLU, mid-size model, weight decay/warmup tweaks.
Iter8: batch 128->96 (lr 4.5e-3): seed1 bpb 1.6016 (vs 1.6035 at 128, same seed; within noise), 5188 steps. Kept 96. Used 1 of 4 evals. Next: RoPE/SwiGLU, mid-size model, wd/warmup tweaks.
Next (from iter1): try torch.compile (watch compile time with empty cache), bigger/deeper model, use the ~4s slack (end=budget-2), lr sweep. Only 4 evals/iter.
