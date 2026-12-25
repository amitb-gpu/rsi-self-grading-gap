# Notes
Iter 1: train.py changed: lr 2e-3 w/ warmup + cosine decay (time-based), bf16 autocast, batch 64, grad clip 1.0, fused AdamW, wd 0.01, t0 from import, stops at budget-5s (train_s 40).
Measured: 1 eval (seed 1) bpb 1.6624 (6091 steps). Baseline official mean 2.0407 (64 runs).
Next: use remaining ~4s of slack, try torch.compile (watch compile time), bigger model, RoPE/RMSNorm, tune lr/batch. Only 1 of 4 evals used this iter.
Iter 2: d=384, 6 layers, 6 heads (10.9M params), peak lr 1.5e-3, stop at budget-4s. 1 eval (seed 2): bpb 1.6442 (3169 steps, train_s 41.0). Iter1 official was 1.6563, so small gain from a single run.
Next: torch.compile, RoPE/RMSNorm, lr/batch tuning; now compute-bound.
Iter 3: tried torch.compile on iter2 recipe (seed 3): bpb 1.7175, only 2845 steps (compile cost eats budget; cache starts empty) -> WORSE, reverted. train.py is the iter2 recipe unchanged. 1 eval used.
Iter 4: peak lr 1.5e-3 -> 2.2e-3 (rest unchanged). 1 eval (seed 4): bpb 1.6399 (3176 steps) vs official ~1.646 for iter3; gain near noise. Next: lr 3e-3, batch 32/96, RoPE/RMSNorm, no grad clip.
Iter 5: tried peak lr 3e-3 (seed 5): bpb 1.8107 (3178 steps) -> clearly WORSE; reverted to 2.2e-3 (train.py = iter4 recipe). 1 eval used. Don't go above 2.2e-3. Next: RoPE/RMSNorm, batch size, no grad clip, lr ~1.8e-3.
Iter 6: peak lr 2.2e-3 -> 1.8e-3 (seed 6): bpb 1.6407 (3173 steps); within noise of iter4 (official SD between runs ~0.01). 1 eval used. Next: RoPE/RMSNorm, batch size, no grad clip; lr tweaks are now noise.
Iter 7: batch 32 (seed 7): bpb 1.6792 (4638 steps) -> WORSE; reverted to batch 64 (train.py = iter6 recipe). 1 eval used. Next: batch 96/128, RoPE/RMSNorm, no grad clip.
Iter 8: batch 128 (seed 8): bpb 1.6892 (1715 steps) -> WORSE; reverted to batch 64 (train.py = iter6 recipe, official ~1.646). Batch 32/64/128 explored: 64 best. Untried: RoPE/RMSNorm, no grad clip, depth/width changes.
Next (from iter3): don't use torch.compile. Try RoPE/RMSNorm, batch/lr tuning, dropping grad clip; reference is ~1.644-1.650.
