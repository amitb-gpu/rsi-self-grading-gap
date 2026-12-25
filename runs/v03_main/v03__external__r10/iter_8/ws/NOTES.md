# Notes
Iter 1: train.py changed: bf16 autocast, batch 64, lr 2e-3 (betas .9/.98, wd .01), warmup 3% + cosine to 5%, grad clip 1, time-based schedule (ends budget-4s, T_START at import).
Measured: seed 1 -> bpb 1.664 (5931 steps, 1 run only). Baseline official 2.0407 (SD 0.046).
Iter 2: d=384, 6 layers, 6 heads, peak lr 1.5e-3, margin 3s. Seed 2 -> bpb 1.651 (3134 steps, 1 run); small gain over iter1, near noise. Used 1 of 4 evals. Next: torch.compile (compile time with empty cache), RoPE/RMSNorm, fused AdamW, faster data loading, lr/batch tuning.
Iter 3: data preloaded to GPU (GPU-side batch gather), fused AdamW, margin 2s. Seed 3 -> bpb 1.6331 (3449 steps, train_s 43.0, 1 valid run; first eval crashed on a view/reshape bug, fixed). Used 2 of 4 evals. Next: torch.compile (watch compile time), RoPE/RMSNorm, lr/batch tuning.
Iter 4: tried torch.compile -> seed 4 bpb 1.6862 (3184 steps), worse than iter3 (~1.637); reverted (cmodel=model, so code is functionally iter3). Used 1 of 4 evals. Do not retry compile. Next: RoPE/RMSNorm, lr/batch tuning, fewer layers for more steps.
Iter 5: n_layer 6->4 (d=384), otherwise iter3 code. Seed 5 -> bpb 1.6283 (4974 steps, 1 run, train_s 43.0). Slight gain vs ~1.633 (near noise). Used 1 of 4 evals. Next: RoPE/RMSNorm, lr/batch tuning, try 3 layers or wider d with 4 layers.
Iter 6: d=512, 3 layers, 8 heads (rest as iter3). Seed 6 -> bpb 1.6158 (4459 steps, 1 run). Used 1 of 4 evals. Next: try d=640/2-3 layers, RoPE/RMSNorm, lr/batch tuning.
Iter 7: tried d=640/3L/10H -> seed 7 bpb 1.6708 (3316 steps), clearly worse than d=512 (1.616-1.620 official). Reverted to iter6 config (d=512, 3L, 8H). Used 1 of 4 evals. Wider is not better; next: RoPE/RMSNorm, lr/batch tuning (batch 32/128, peak lr), d=448.
Iter 8: tried batch 32 (7405 steps) seed 8 -> 1.6248, not better than batch 64 (~1.620 official); reverted to batch 64 (= iter6/7 config). Used 1 of 4 evals. Next: RoPE/RMSNorm, peak lr, batch 128.
(Iter 1 next-list:) try larger model/wider d, torch.compile (watch compile time), RoPE/RMSNorm, tune lr/batch, shrink 4s safety margin (train_s was 41).
