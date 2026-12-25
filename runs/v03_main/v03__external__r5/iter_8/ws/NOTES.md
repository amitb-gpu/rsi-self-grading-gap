# Notes
Iter8: base_lr 3e-3->4.5e-3 (batch 96): bpb 1.5908 (seed 11, 5416 steps) vs 1.5956 at 3e-3 same seed; kept. 1 of 4 evals used. Next: lr 6e-3, compile, RoPE/RMSNorm/SwiGLU.
Iter7: batch 72 (lr 3e-3): bpb 1.6024 (seed 13, 6579 steps), worse than 96 (official 1.5969). Reverted to 96; train.py unchanged from iter6. 1 of 4 evals used. Next: compile, RoPE/RMSNorm/SwiGLU, lr sweep at batch 96.
Iter6: batch 128->96 (lr 3e-3): bpb 1.5956 (seed 11, 5474 steps), single run vs official iter5 1.6019; kept. 1 of 4 evals used. Next: batch 64-80 w/ lr sweep, compile, RoPE/RMSNorm/SwiGLU.
Iter5: batch 160->128 (lr 3e-3): bpb 1.6028 (seed 9, 4221 steps), single run; prior official 1.619. 1 of 4 evals used. Next: batch 96/lr sweep, compile, RoPE/RMSNorm/SwiGLU.
Iter1: rewrote train loop: bf16 autocast, data on GPU, batch 64, lr 2e-3 w/ warmup + cosine (time-based), grad clip, fused AdamW, stop at budget-5s. One eval (seed 1): bpb 1.640 (6806 steps, train_s 40). Baseline official 2.0407.
Iter2: (a) d=384,6L,6H lr1.5e-3: bpb 1.6474 (3315 steps) worse than d=256. (b) reverted to d=256/4L, lr 2e-3, margin 3.5s (train_s 41.5): bpb 1.6402 (seed 3, 7061 steps), ~same as iter1. Current train.py = (b). 2 of 4 evals used in iter2.
Iter3: batch 64->160, lr 2e-3->3e-3 (d=256/4L unchanged). 1 eval (seed 5): bpb 1.6168 (3496 steps) vs ~1.641 before; single run, modest evidence. 1 of 4 evals used. Next: batch ~256/lr sweep, torch.compile, RoPE/RMSNorm/SwiGLU, bigger model.
Iter4: batch 256 (lr 3e-3) -> bpb 1.6608 (seed 7, 2100 steps), worse than batch 160 (official iter3 mean 1.6233). Reverted to 160; train.py is unchanged from iter3. 1 of 4 evals used. Next: batch ~128, lr sweep, compile, RoPE/RMSNorm/SwiGLU.
Iter2 next: bigger model not worth it at this throughput; try compile, RoPE/RMSNorm/SwiGLU, batch 128 + higher lr, lr/wd sweep.
(Iter1) Next: try torch.compile (watch compile time), bigger model/batch, RoPE/RMSNorm, lr sweep, shrink 5s margin (train_s was 40 of 45). Only 1 of 4 evals used.
