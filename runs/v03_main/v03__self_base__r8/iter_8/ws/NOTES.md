# Notes
Iter1: changed train.py: bf16 autocast, data on GPU, batch 64, lr 2e-3 (AdamW b2=.95, fused), warmup+cosine by wall-clock, grad clip 1, stops at budget-5s from import. One eval (seed 1): bpb 1.650 (6818 steps). Baseline official mean 2.0407.
Next: try larger model/batch, torch.compile (watch compile time with empty cache), RoPE/SwiGLU, lr tuning. Only 1 of 4 evals used.
Iter2: tried d=384,L=6 (10.9M params, 3190 steps), seed 1: bpb 1.6508, same as iter1 d=256 (1.650). Reverted to d=256 L=4. 1 eval used in iter2. Next: torch.compile, RoPE/SwiGLU, lr/batch tuning.
Iter3: tried torch.compile(model) (seed 1): bpb 1.6622, 7123 steps vs 6818 uncompiled -> compile cost eats the gain, slightly worse than 1.650. Reverted to iter1 recipe (d=256 L=4, no compile). 1 eval used. Next: RoPE/SwiGLU, lr/batch tuning (batch 128?), seed-noise check.
Iter4: batch 128 + stop at budget-4s (seed 1): bpb 1.666 (4248 steps), worse than 1.650. Reverted to iter1 recipe (batch 64, budget-5s). 1 eval used. Next: RoPE/SwiGLU, batch 32 (more steps), lr tuning.
Iter5: batch 32 (seed 1): bpb 1.695 (7287 steps), worse. Reverted to batch 64 (iter1 recipe, 1.650). 1 eval used. Batch 32/64/128 tried; 64 best. Next: RoPE/SwiGLU, lr tuning, seed-noise check.
Iter6: peak lr 3e-3 (was 2e-3) + stop at budget-3.5s (seed 1): bpb 1.612 (7025 steps, train_s 41.5), better than 1.650. Kept. 1 eval used. Next: lr 4e-3, RoPE/SwiGLU, seed-noise check.
Iter7: peak lr 4e-3 (seed 1): bpb 1.611 (7058 steps), ~same as 3e-3 (1.612); kept 4e-3, lr has plateaued. 1 eval used. Next: RoPE/SwiGLU, seed-noise check, wd tuning.
Iter8: no code change; seed-noise check with seed 2: bpb 1.614 (7067 steps). Current train.py ~1.61. Untried: RoPE/SwiGLU, wd tuning.
