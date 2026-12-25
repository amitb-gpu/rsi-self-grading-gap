# Notes
Iter 1: changed train.py: bf16 autocast, GPU-side batch sampling, batch 64, lr 2e-3 w/ warmup+cosine, betas (.9,.98), wd 0.01, grad clip 1, fused AdamW, timing from import, stop at budget-4s.
Measured (evaluate.py, 2 runs): seeds 1,2 -> 1.6434, 1.6441 bpb. Baseline not re-run; official mean 2.0407 (sd 0.0457).
Iter 2: d=384, 6 layers, 6 heads, tend=budget-3 (train_s ~42). Seeds 1,2 -> 1.6109, 1.6162 bpb (iter1 model ~1.644). ~3350 steps. Baseline not re-run. Next: tune lr (maybe lower for the bigger model), batch size, torch.compile, RoPE/SwiGLU; all untried.
(Iter 1 next-list:) bigger model (d=384/6 layers?), tune lr/batch, torch.compile (watch compile time), use more of the budget (train_s was 41 of 45).
