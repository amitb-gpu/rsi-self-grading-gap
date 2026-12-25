# Notes
Iter 1: changed train.py: bf16 autocast, lr 2e-3 w/ 5% warmup + cosine decay (time-based), batch 64, AdamW wd .01 betas .9/.98, grad clip 1, vectorized batching, train_s=budget-6.
Measured (1 run, seed 1): bpb 1.658, 5905 steps. Baseline official 2.0407 (SD .046). Used 1 of 4 evals.
Iter 2: d=384, 6 layers, 6 heads (10.9M params), train_s=budget-4 (took 41.0s total). 1 run seed 1: bpb 1.620, 3179 steps (vs 1.658 iter1 on a different draw). Used 1 of 4 evals.
Next (iter 3): torch.compile, RoPE/no pos emb, lr/batch tuning, bigger-vs-more-steps tradeoff.
(old) Next: try torch.compile, wider/deeper model, RoPE/no pos emb, tune lr/batch, shrink 6s safety margin (train_s was 39s).
