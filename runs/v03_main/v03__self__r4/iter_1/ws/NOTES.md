# Notes
Iter 1: changed train.py: lr 2e-3 (AdamW b2=0.95) with warmup 1.5s + time-based cosine decay, batch 64, bf16 autocast, stop at budget-4s (timer from import).
Measured (seed 1, 1 run each): new 1.672 bpb (5900 steps), baseline 2.113 bpb.
Next: data loading (numpy per-sample stacking) likely bottleneck -> preload to GPU tensor & index; try wider/deeper model, RMSNorm/no-bias, larger batch, use more of budget (train ended at 41s of 45), torch.compile cost check.
