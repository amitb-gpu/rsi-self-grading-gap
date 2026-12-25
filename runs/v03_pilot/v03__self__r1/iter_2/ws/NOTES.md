# Notes
Iter 1: changed baseline to bf16 autocast, batch 64, lr 2e-3 (warmup 3% + cosine to 5%), AdamW betas .9/.95, grad clip 1, fused AdamW, time-based schedule ending at budget-4s, vectorized batch gather, timer from import.
Measured (seed 1, single run each): new 1.658 bpb (6690 steps), baseline 2.058 bpb. 2 of 4 evals used.
Next: try larger model / RoPE / SwiGLU / bigger batch, torch.compile (watch compile time), tune lr; train ends ~41s so could tighten margin. Only single-seed noise estimate so far.
Iter 2: tried d=384/6L/6 heads (3255 steps): 1.6636 bpb (seed 1) vs 1.658 for d=256/4L, so no gain and I reverted it. 1 eval used in iter 2. train.py is the iter-1 recipe. Next: RoPE/SwiGLU, torch.compile, tighter time margin (ends ~41s), several seeds for noise.
