# Notes
Iter 1: changed train.py: lr 2e-3 (AdamW b2=0.95) with warmup 1.5s + time-based cosine decay, batch 64, bf16 autocast, stop at budget-4s (timer from import).
Measured (seed 1, 1 run each): new 1.672 bpb (5900 steps), baseline 2.113 bpb.
Iter 2: data preloaded to GPU (random-index gather), stop at budget-2.5s (train_s ~42.5, no overrun).
 - d=384, 6 layers, 6 heads (10.9M params, 3350 steps): 1.645 bpb (seed 1) <- current train.py
 - d=256, 6 layers (4.9M, 4971 steps): 1.666 bpb
 Single runs, noise unknown. Baseline not re-measured this iter (2.113 from iter 1).
 Note: compound bash commands (cd; cp && sed) got refused; use Edit tool + separate calls.
Next: torch.compile (check compile cost within budget), RMSNorm/no-bias, lr tuning for bigger model, batch size 128, fused AdamW, eval noise via other seeds.
