# Notes
Iter 1: changed train.py: bf16 autocast, batch 64, lr 2e-3 AdamW(0.9,0.95, wd .01), 3% warmup + time-based cosine to 5%, grad clip 1, stop at budget-4s, fused AdamW.
Measured (1 eval, seed 1): bpb 1.659 (41s train, 6116 steps). Baseline official mean 2.0407 (sd .046). Only 1 of 4 evals used; single seed.
Next: try wider/deeper model, torch.compile (watch compile time), larger batch, tune lr, use remaining ~3s of budget.

Iter 2: model now d=384, L=6, H=6 (10.9M params, 3141 steps in 41s). 1 eval, seed 1: bpb 1.642 (iter 1 was 1.659 on same seed; single-run difference, noise unknown). 1 of 4 evals used.
Next: torch.compile (watch compile time), lr/batch tuning, use more of budget (currently stops at budget-4s).

Iter 3: 3 of 4 evals used. Two evals of the unchanged iter-2 recipe (seed 1; my first edits had silently failed) gave 1.6438 and 1.6494, so same-seed run-to-run noise is ~0.005 (iter 2's 1.642 fits). Tried batch 32 + lr 1.5e-3 (4646 steps): 1.6647, worse; reverted. train.py = iter-2 recipe (d384 L6, batch 64, lr 2e-3). Mean of 3 runs of current recipe ~1.645. Official baseline 2.0407.
Next: torch.compile (watch compile time with empty cache), try batch 96/128 with lr 3e-3, use more of the budget (stops at budget-4s now). Differences <0.005 are noise.

Iter 4: only change: stop at budget-2.5 (was -4). 1 eval, seed 1: bpb 1.6324 (3258 steps, train_s 42.5). Probably ~0.01 better than iter-2 recipe (~1.645) but noise ~0.005. Official baseline 2.0407.
Next: torch.compile (empty cache => compile time), batch 96/128 with lr 3e-3, other architecture tweaks.

Iter 5: tried batch 128 + lr 3e-3 (1758 steps): 1.7194 on seed 1, clearly worse; reverted to iter-4 recipe (batch 64, lr 2e-3, stop at budget-2.5). 1 of 4 evals used. Best known ~1.632-1.645 (noise ~.005). Official baseline 2.0407.
Next: torch.compile (empty cache), try lr 1.5e-3 or 3e-3 at batch 64, architecture tweaks. Batch 32 and 128 are both worse than 64.

Iter 6: 2 of 4 evals used (seed 1). Peak lr sweep at batch 64: 3e-3 -> 1.7669 (bad), 1.4e-3 -> 1.6580, 2e-3 -> ~1.632-1.645 (earlier iters). 2e-3 is near optimum; reverted. train.py = iter-4 recipe. Official baseline 2.0407.
Next: torch.compile (empty cache => compile time), architecture tweaks (RoPE, SwiGLU, weight tying), wd, warmup.

Iter 7: no code change (train.py = iter-4 recipe). 1 of 4 evals used: seed 2 -> 1.6453 (3248 steps). With seed 1 run of 1.6324, current recipe ~1.64 (noise ~.005-.01). Official baseline 2.0407.
Next: torch.compile (empty cache), RoPE/SwiGLU, final lr decay to 0, wd.

Iter 8: tried final lr floor 1% (was 5%): seed 2 -> 1.6520 vs 1.6453 with 5% (same seed; within noise, not better). Reverted. train.py = iter-4 recipe. 1 of 4 evals used. Recipe estimate ~1.643 (runs: 1.632, 1.645, 1.652). Official baseline 2.0407.
Untried: torch.compile, RoPE/SwiGLU, weight tying, wd.
