# Notes
Iter 1: train.py now: d=384, 6 layers, bf16 autocast, batch 64, AdamW lr 1e-3 (betas .9/.95), warmup 100 + cosine to 5%, grad clip 1, GPU-resident data, time measured from import, stops at budget-4s (train_s ~41).
Measured (seed 1, 2 evals used of 4): new 1.696 bpb (3288 steps); baseline 2.119 bpb (6079 steps). Single seed each.
Next: try torch.compile (watch compile time), tune size/lr/batch, use more of budget (stop ~budget-2.5s), RMSNorm/SwiGLU, bigger batch.
Iter 2 (2 evals used): torch.compile is bad (seed 2: 1.917 bpb, only 2602 steps; compile eats ~10+s). Reverted (cmodel = model). Now stops at budget-2.5 (train_s 42.5): seed 2 -> 1.702 bpb, 3420 steps (iter 1 seed 1 was 1.696; difference is within noise).
Iter 3 (1 eval used): d=256, 6 layers, 4 heads, peak lr 1.5e-3 -> seed 2: 1.672 bpb, 4987 steps (vs 1.702 for d=384 same seed). Kept. Next: even smaller/faster or lr 2e-3, batch size, RMSNorm/SwiGLU.
Iter 4 (1 eval used): peak lr 1.5e-3 -> 2.5e-3 (d=256, 6L): seed 2 -> 1.628 bpb (vs 1.672), 4984 steps. Kept. Single seed. Next: lr 3.5e-3, batch size, RMSNorm/SwiGLU, weight decay.
Iter 5 (1 eval used): peak lr 2.5e-3 -> 3.5e-3: seed 2 -> 1.601 bpb (vs 1.628), 4984 steps. Kept. Single seed. Next: lr 5e-3, batch size, RMSNorm/SwiGLU, weight decay, warmup.
Iter 6 (1 eval used): peak lr 3.5e-3 -> 5e-3: seed 2 -> 1.586 bpb (vs 1.601), 4987 steps. Kept. Single seed. Next: lr 7e-3 (gains shrinking), batch size, RMSNorm/SwiGLU, weight decay, warmup.
Iter 7 (1 eval used): peak lr 7e-3 -> seed 2: 1.5855 bpb (vs 1.586 at 5e-3): plateau; kept 5e-3. LR tuning done. Next: batch size, RMSNorm/SwiGLU, weight decay, warmup, depth/width.
Iter 8 (1 eval used): batch 64 -> 128 (lr 5e-3): seed 2 -> 1.5838 bpb, 3047 steps (vs 1.586 at batch 64); within noise, kept. Untested: RMSNorm/SwiGLU, weight decay, warmup, depth/width.
(Iter 2 next-list:) tune size/lr/batch (a smaller/faster model may win with ~3.4k steps), RMSNorm/SwiGLU, bigger batch, non-compile speedups. All untested.
