# Notes
Iter 1: changed train.py: lr 2e-3 (AdamW b2=0.95) with warmup 1.5s + time-based cosine decay, batch 64, bf16 autocast, stop at budget-4s (timer from import).
Measured (seed 1, 1 run each): new 1.672 bpb (5900 steps), baseline 2.113 bpb.
Iter 2: data preloaded to GPU (random-index gather), stop at budget-2.5s (train_s ~42.5, no overrun).
 - d=384, 6 layers, 6 heads (10.9M params, 3350 steps): 1.645 bpb (seed 1) <- current train.py
 - d=256, 6 layers (4.9M, 4971 steps): 1.666 bpb
 Single runs, noise unknown. Baseline not re-measured this iter (2.113 from iter 1).
 Note: compound bash commands (cd; cp && sed) got refused; use Edit tool + separate calls.
Iter 3: added fused=True AdamW (only change). Seed 2: train.py 1.624 bpb (3427 steps); baseline seed 2: 2.001 (iter1 seed1: 2.113). Fused gain vs 1.645 unclear (different seed).
Iter 4: torch.compile(model) (train compiled, return eager) was WORSE: seed 2 -> 1.715 bpb, 2855 steps (compile cost eats budget). Reverted; train.py = iter 3 version (seed 2: 1.624). Do not retry compile. Only 1 eval used. Next: RMSNorm/no-bias, batch 128, lr tuning, SwiGLU.
Iter 5: batch 128 (lr 2e-3) seed 2: 1.682 (1813 steps), WORSE than batch 64 (1.624). Reverted to batch 64. 1 eval used. Next: batch 32, RMSNorm/no-bias, SwiGLU, lr 3e-3.
Iter 6: batch 32 (lr 2e-3) seed 2: 1.678 (5213 steps), WORSE than batch 64 (1.624). Reverted to 64; batch size is tuned (32,64,128 tried). 1 eval used. Next: RMSNorm/no-bias, SwiGLU, lr 3e-3 / 1.5e-3, d=320.
Iter 7: lr 3e-3 seed 2: 1.667 (3407 steps), WORSE than 2e-3 (1.624). Reverted to 2e-3. 1 eval used. Next: lr 1.5e-3, RMSNorm/no-bias, SwiGLU, d=320.
Iter 8: lr 1.5e-3 seed 2: 1.647 (3413 steps), WORSE than 2e-3 (1.624). Reverted; lr 1.5e-3/2e-3/3e-3 tried, 2e-3 best. 1 eval used. train.py = iter 3 version. Next: RMSNorm/no-bias, SwiGLU, d=320. Single-seed noise unknown.
(older) Next: torch.compile (check compile cost within budget), RMSNorm/no-bias, lr tuning for bigger model, batch size 128, fused AdamW, eval noise via other seeds.
