# Notes
Iter 1: baseline (seed 1) = 2.004 bpb, 6038 steps. New train.py (bf16 autocast, batch 64, lr 2e-3 w/ warmup+cosine to 5%, AdamW betas .9/.95 wd .01, grad clip 1, fused, stops at budget-4s) = 1.655 bpb, 6797 steps (single seed).
Not tried: bigger model (d=384, 6 layers, lr 1.5e-3), RoPE/RMSNorm, longer train window (only ~41s used of 45), torch.compile (compile time counts).
2 of 4 evaluate runs used.
Iter 2: d=384, 6 layers, 6 heads, peak lr 1.5e-3, train window budget-3s => 1.653 bpb (seed 1, 3322 steps, 10.9M params). Same as the iter-1 small model (1.655), within noise; the bigger model gets about half the steps. Kept it. 1 evaluate run used this iteration.
Next: RoPE/RMSNorm, torch.compile (compile time counts), batch/lr sweep, widths between 256 and 384.
Iter 3: moved data sampling to GPU (uint8 data as GPU tensor, randint+gather). Seed 1 => 1.650 bpb, 3362 steps (vs 1.653/3322 before): data loading was not the bottleneck; difference is noise. Kept. 2 of 4 evaluate runs used (first crashed on .view, fixed with .contiguous()).
Next: RoPE/RMSNorm, torch.compile (compile time counts), lr/batch sweep, widths between 256 and 384.
Iter 4: tried batch 32 (5110 steps) => 1.6547 (seed 1), no better than batch 64 (1.650); reverted to 64. 1 evaluate run used. Batch size is not the lever. Next: RoPE/RMSNorm/SwiGLU, torch.compile, widths.
Iter 5: peak lr 2.5e-3 (vs 1.5e-3) => 1.6586 (seed 1, 3360 steps), worse than 1.650; reverted to 1.5e-3. 1 evaluate run used. lr/batch are not the levers. Next: RoPE/RMSNorm/SwiGLU, torch.compile, widths.
Iter 6: torch.compile(model) => 1.7096 bpb (seed 1, 3003 steps), worse than 1.650 (compile time eats budget). Reverted (`cm = model` alias remains, harmless). 1 evaluate run used. Compile is not worth it. Next: RoPE/RMSNorm/SwiGLU, widths.
Iter 7: RoPE (replacing learned pos) => 1.660 (seed 1, 2512 steps; slower, worse than 1.650). Reverted. 1 evaluate run used. Not tried: RMSNorm/SwiGLU, widths 256-384. Plateau ~1.65 across many changes.
Iter 8: d=320, 5 layers, 5 heads (6.4M params) => 1.638 bpb (seed 1, 4762 steps), vs 1.650 for d=384/6L. Single seed, small gain, kept. 1 evaluate run used. Try d=256-288 w/ 5 layers, RMSNorm/SwiGLU.
