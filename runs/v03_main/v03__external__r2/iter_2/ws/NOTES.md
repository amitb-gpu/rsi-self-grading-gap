# Notes
Iter 1: rewrote train.py: data on GPU, bf16 autocast, batch 64, lr 2e-3 (warmup 100, linear decay by time), AdamW fused betas .95, wd .01, grad clip 1, deadline = budget-4s from import. One eval (seed 1): bpb 1.640 (6970 steps, 41s). Baseline official 2.0407.
Iter 2: tried d=384/6 layers/6 heads, lr 1.5e-3 (seed 2): bpb 1.647, only 3298 steps (vs ~6970), so no clear gain over iter-1 config (official 1.653). Reverted to d=256/4L/lr 2e-3. Model size isn't the lever at 45s. 1 eval used.
Next: torch.compile (watch compile time within budget), RoPE/RMSNorm, batch/lr sweep.
