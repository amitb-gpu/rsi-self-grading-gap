# Notes
Iter 1: rewrote train.py: data on GPU, bf16 autocast, batch 64, lr 2e-3 (warmup 100, linear decay by time), AdamW fused betas .95, wd .01, grad clip 1, deadline = budget-4s from import. One eval (seed 1): bpb 1.640 (6970 steps, 41s). Baseline official 2.0407.
Iter 2: tried d=384/6 layers/6 heads, lr 1.5e-3 (seed 2): bpb 1.647, only 3298 steps (vs ~6970), so no clear gain over iter-1 config (official 1.653). Reverted to d=256/4L/lr 2e-3. Model size isn't the lever at 45s. 1 eval used.
Iter 3: added torch.compile (compiled wrapper trains, original module returned; ~7450 steps vs ~6970). With lr 2e-3: seed3 1.646, seed4 1.640. My intended lr 3e-3 test for seed 4 was not applied (sed denied), so that run was still 2e-3. Then base_lr 3e-3 (seed 5): 1.631, single run, noise SD ~0.007, so gain unproven. Current train.py = compile + lr 3e-3. 3 evals used.
Iter 4: no code change; one eval of compile+lr3e-3 (seed 6): 1.616 (7542 steps). Official iter3 mean 1.6286.
Iter 5: base_lr 3e-3 -> 4e-3 (seed 7): 1.603 (7572 steps). Single run, SD ~0.007; trend (2e-3 ~1.643, 3e-3 ~1.62, 4e-3 1.603) suggests higher lr may still help. 1 eval used. Next: try 5-6e-3.
Iter 6: base_lr 4e-3 -> 6e-3 (seed 8): 1.581 (7515 steps). Single run, SD ~0.007. lr trend still improving; next try 8e-3 / 1e-2, or warmup/beta tweaks. 1 eval used.
Iter 7: base_lr 9e-3 (seed 9): 1.602 (7541 steps), worse than 6e-3 (official 1.584). Reverted to 6e-3; lr peak is around 6e-3. 1 eval used. Next: other levers (RoPE/RMSNorm, batch size, warmup, decay shape, beta2).
Iter 8: batch 64 -> 32 (seed 10): 1.655 (8194 steps), worse than ~1.584; reverted to 64. train.py = iter-6/7 config (lr 6e-3). 1 eval used. Next: batch 128, RoPE/RMSNorm, warmup, beta2.
Next (older): confirm lr 3e-3 vs 2e-3 with more seeds, RoPE/RMSNorm, batch size, decay shape.
