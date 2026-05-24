# Vast.ai Runbook — Thesis Pipeline (CNN-LSTM-Attention covariance forecast)

End-to-end flow for running the `thesis-sweep` grid (Sec 3.5.5: 2 cells × 11 folds × 3 seeds = 66 primary runs, plus 8 cells × 11 × 3 = 264 ablation runs, plus 11-fold DCC-GARCH benchmark) on a rented GPU.

Last measured: 2026-05-24, H200 (141 GB VRAM), 28 vCPU @ 3.8 GHz, 258 GB RAM, $3.69/hr (only H200 offer available that day). Use H200 as the default card for this pipeline.

**Headline numbers from the 2026-05-23/24 full run:**
- 66 primary runs: ~2h15min wall on H200 @ 10 workers, 0 failed
- 11 DCC folds: ~5 min wall (CPU only)
- 264 ablation runs: ~8h wall on H200 @ 8 workers, 0 failed
- Total bill: ~$40 end-to-end on H200 (~11h × $3.69)

**Architecture cells discovered on disk:** 2 primary orderings + 8 ablation perturbations = **10 nominal cells**, but the `model.attn_heads` cell coincided with primary defaults in the 2026-05-23 sweep — 9 distinct cells effectively realized. The ablation YAML was subsequently fixed (`attn_heads: 16` → `attn_heads: 8`) so the next sweep realizes all 10 cells.

**Registry contract (post-2026-05-24):** every row carries `cell_hash = cfg.hash()` (full architecture-cell hash, includes model fields) in addition to `cfg_hash = cfg.cfg_hash()` (narrow data/features/target hash used for feature-cache keying). Append-only dedup is keyed on `(cell_hash, fold, seed)`. Aggregation tables (`thesis-report` / `thesis-render-plots`) default to `method_col="cell_hash"`. The legacy `cfg_hash` is preserved for backwards compat but should not be used as the grouping key — it collapses model-only ablations.

CLI is already authed and the local SSH key is registered with vast.ai — skip step 0 unless you are on a fresh laptop.

## 0. One-time local setup (skip if already done)

```bash
pip install vastai
vastai set api-key YOUR_API_KEY
vastai create ssh-key "$(cat ~/.ssh/id_ed25519.pub)"          # register pubkey BEFORE creating any instance
ssh-add --apple-use-keychain ~/.ssh/id_ed25519                # macOS keychain — required for passphrase-protected keys
```

Verify:

```bash
vastai show user | head -5
vastai show ssh-keys
ssh-add -l
```

## 1. Pick offer

**The bottleneck profile shifted between runs.** Earlier measurement (2026-05-04) put the diagnose phase at ~9 min CPU per run; latest measurement (2026-05-20) shows ~2.3 min total per run on the same GPU class with a fresher feature cache. Either way, two resources dominate:

| Resource | Why | Floor |
|---|---|---|
| **GPU VRAM** | Each fold-parallel worker holds a CUDA context + cudnn workspace + activations. ~6 GB peak with default cudnn settings. | ≥24 GB for 2-way, ≥60 GB for 8-way, ≥110 GB for 12-way |
| **cpu_ghz × cores** | Diagnose phase (matplotlib + numpy backtest) is single-thread per worker. | ≥3.8 GHz × 16+ cores |
| **RAM** | Workers spike during diagnose (~6–8 GB each). | ≥128 GB at 16-way |
| **Disk** | feature_cache balloons to 20+ GB after a few primary/ablation cfg_hashes; runs/ adds 5–10 GB. | **`--disk 80` minimum** |

**Verified-good config (recommended):**

```bash
vastai search offers \
  'gpu_name in [H200] reliability>0.98 rentable=true num_gpus=1 \
   direct_port_count>=1 cpu_ghz>=3.8 cpu_cores>=24 cpu_ram>=128' \
  -o 'dph+' | head -10
```

- **H200 (141 GB VRAM)** is the default sweet spot: biggest memory headroom and much better throughput on larger attention settings. Use this for fast, stable runs.
- RTX 4090 (24 GB) is a fallback if no H200 is currently available; it caps practical parallelism around 2-way.
- **Skip H100 / A100 / L40S / 5090** unless you have also wired up AMP + torch.compile + dataloader workers. Current code is still CPU-heavy enough that top-end cards can be underutilized.

**For maximum parallelism on big ablations** (10–12 workers with the H200, ~8h for the 264-run ablation sweep; cell A `attn_heads=8` and cell C `lstm_hidden=256` are the heaviest):

```bash
vastai search offers \
  'gpu_name in [H200] reliability>0.98 rentable=true num_gpus=1 \
   direct_port_count>=1 cpu_ghz>=3.8 cpu_cores>=32 cpu_ram>=256 disk_space>=120' \
  -o 'dph+' | head -10
```

Use this H200-centric launch envelope for capacity planning:

- **Start at `--workers 10`** for the full primary/ablation workload.
- **If you have stable startup + no OOM**, try `--workers 12` only for short cells.
- **If VRAM pressure appears**, drop to `--workers 8` and keep the same experiment settings.

Note the `ID` column of the row you pick.

## 2. Launch instance

**Use `--disk 80` or higher.** The default 30 GB ran out at 113/264 ablation runs in the earlier 2026-05-20 sweep because feature_cache cumulatively pulled in ~23 GB across 5 cfg_hashes plus ~6 GB of runs/. The 2026-05-24 full 264-run sweep on `--disk 80` peaked at ~54 GB used / 80 GB available (~67%) with no ckpt cleanup; safe headroom.

```bash
OFFER_ID=<paste_id_here>
INSTANCE_ID=$(vastai create instance $OFFER_ID \
  --image pytorch/pytorch:2.5.1-cuda12.4-cudnn9-runtime \
  --disk 80 \
  --ssh --direct \
  2>&1 | python3 -c "import sys,re,ast; print(ast.literal_eval(re.search(r'\{.*\}', sys.stdin.read()).group(0))['new_contract'])")
echo "Instance: $INSTANCE_ID"
```

Wait until running:

```bash
until vastai show instance $INSTANCE_ID --raw 2>/dev/null \
      | python3 -c "import json,sys; sys.exit(0 if json.load(sys.stdin).get('actual_status')=='running' else 1)"; do
  sleep 15; echo waiting...
done
```

Resolve direct SSH endpoint (lower latency than proxy):

```bash
eval $(vastai show instance $INSTANCE_ID --raw | python3 -c "
import json,sys
d = json.load(sys.stdin)
ip = d['public_ipaddr']
port = d['ports']['22/tcp'][0]['HostPort']
print(f'export GPU_HOST={ip} GPU_PORT={port}')
")
echo "SSH: root@$GPU_HOST:$GPU_PORT"
```

Smoke-test:

```bash
ssh -o StrictHostKeyChecking=no -p $GPU_PORT root@$GPU_HOST \
  "nvidia-smi -L && python -c 'import torch; print(torch.__version__, torch.cuda.is_available())'"
```

If you plan to enable `THESIS_TORCH_COMPILE=1` (see §5), install gcc up-front — the image ships without it:

```bash
ssh -p $GPU_PORT root@$GPU_HOST "apt-get update -qq && apt-get install -y -qq build-essential"
```

## 3. Ship repo + feature cache

The GitHub repo is **private** — `git clone` on the remote will not work. Always `rsync` from the local checkout.

```bash
cd /Users/nicolas/Desktop/Repos/zhaw_thesis

rsync -az \
  -e "ssh -o StrictHostKeyChecking=no -p $GPU_PORT" \
  --exclude='.git/' \
  --exclude='.conda/' \
  --exclude='.claude/' \
  --exclude='__pycache__/' \
  --exclude='*.pyc' \
  --exclude='.DS_Store' \
  --exclude='.pytest_cache/' \
  --exclude='.ruff_cache/' \
  --exclude='.mypy_cache/' \
  --exclude='final_code/runs/' \
  --exclude='final_code/.venv/' \
  --exclude='final_code/src/thesis.egg-info/' \
  --exclude='writing/' \
  --exclude='autoresearch-results*.tsv' \
  ./ root@$GPU_HOST:/workspace/zhaw_thesis/
```

`final_code/feature_cache/` (~1–2 GB at start, grows during sweep) ships with it. `final_code/.venv/` is excluded — the remote uses the conda Python from the PyTorch image. `writing/` is excluded — the GPU has no business compiling LaTeX. `final_code/runs/` is excluded so prior local results don't collide with the remote registry.

**Wait for rsync to finish before pip install** — the first run of this runbook installed the package against a half-transferred source tree, which yielded `ModuleNotFoundError: No module named 'thesis.cli.smoke'`. If unsure, `ssh ... "ls /workspace/zhaw_thesis/final_code/src/thesis/cli/ | wc -l"` should be ≥13.

## 4. Install package on instance

```bash
ssh -p $GPU_PORT root@$GPU_HOST \
  "cd /workspace/zhaw_thesis && pip install --quiet -e 'final_code[dev]' --root-user-action ignore"
```

Quick sanity check:

```bash
ssh -p $GPU_PORT root@$GPU_HOST "cd /workspace/zhaw_thesis && thesis-smoke"
```

`thesis-smoke` runs a synthetic end-to-end check in ~30 s. Expect to see the new `device=cuda:0 name=... vram_total=...` log line from `train/loop.py`. If smoke fails, do not start the sweep.

## 5. Run the sweep

**DO NOT shard by spawning multiple `thesis-sweep` processes.** The sweep CLI is *already* fold-parallel internally — it spawns a worker pool sized by `--workers` (default `min(11, cpu_count()//2)`). Spawning N copies of `thesis-sweep` creates N² total workers and OOMs the GPU.

Use one `thesis-sweep` call with `--workers tuned to VRAM`.

### Recommended single-launch config (verified 2026-05-24)

```bash
ssh -p $GPU_PORT root@$GPU_HOST "cd /workspace/zhaw_thesis && \
  PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
  nohup thesis-sweep --grid final_code/configs/primary_grid.yaml \
                     --folds 1-11 --seeds 0-2 --workers 10 \
                     > run_primary.log 2>&1 < /dev/null &"
```

- **`--workers 10`** is the practical default for H200: enough parallelism without saturating 141 GB VRAM in steady-state. Each worker still peaks around ~6 GB on default configs.
- For larger `attn_dim` / `lstm_hidden` regimes, keep `--workers 8`.
- On fallback cards (24 GB), drop to **`--workers 2`**.
- **`PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True`** reduces caching-allocator fragmentation; helps multi-worker headroom.
- **`< /dev/null`** detaches stdin so the SSH session can close cleanly.

### Ablation sweep

Needs `--base-run` derived from primary. Pick the run_id with the best val loss:

```bash
ssh -p $GPU_PORT root@$GPU_HOST "cd /workspace/zhaw_thesis && \
  BASE_RUN=\$(python -c 'from thesis.aggregation.registry import load_registry; \
    print(load_registry().sort_values(\"val_frob2_logcov\").iloc[0][\"run_id\"])') && \
  PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True \
  nohup thesis-sweep-ablation --grid final_code/configs/ablation.yaml \
                              --base-run \$BASE_RUN --workers 8 \
                              > run_ablation.log 2>&1 < /dev/null &"
```

### DCC-GARCH benchmark

CPU-only, ~10 min for 11 folds. **Use absolute paths** — nohup loses the cwd otherwise:

```bash
ssh -p $GPU_PORT root@$GPU_HOST \
  "nohup bash -c 'cd /workspace/zhaw_thesis && thesis-benchmark \
     --cfg /workspace/zhaw_thesis/final_code/configs/dcc_garch.yaml \
     --folds 1-11' > /workspace/zhaw_thesis/run_dcc.log 2>&1 < /dev/null &"
```

### Optional: AMP / torch.compile

The training loop supports two env-gated speedups; both are **off by default** because the last run hit known issues:

- `THESIS_AMP=bfloat16` — bfloat16 autocast. Currently triggers `expected scalar type BFloat16 but found Float` in `VechHead` (`models/heads.py:28`). One-line fix: cast `M` to `v.dtype`. **Do not enable until that lands.**
- `THESIS_TORCH_COMPILE=1` — `torch.compile(model, mode=reduce-overhead)`. Requires `build-essential` on the image. Workspace overhead is non-trivial; lower `--workers` by 1 if enabling.
- `THESIS_CUDNN_BENCHMARK=1` — cudnn autotune. Off by default because autotune grabs near-all VRAM as workspace, OOMing parallel sweeps. **Only enable for single-worker runs.**

### Monitoring

The per-run completion event in the log is `run_one: done run_id=... wall=...s` (not the per-epoch lines, which can fire many times per second). Reliable progress probe:

```bash
ssh -p $GPU_PORT root@$GPU_HOST \
  "find /workspace/zhaw_thesis/final_code/runs -maxdepth 2 -name metrics.json | wc -l"
```

Tail the log:

```bash
ssh -p $GPU_PORT root@$GPU_HOST "tail -F /workspace/zhaw_thesis/run_primary.log" \
  | grep --line-buffered -E "wall_s=|sweep complete|run failed|OOM"
```

### Killing a sweep (cleanly)

`pkill -f thesis-sweep` only kills the parent. The multiprocessing pool children show up as `python3 -c from multiprocessing.spawn import spawn_main ...` and need to be killed separately:

```bash
ssh -p $GPU_PORT root@$GPU_HOST \
  "for p in \$(ps -ef | grep -E 'thesis|spawn_main' | grep -v grep | awk '{print \$2}'); do \
     kill -9 \$p 2>/dev/null; \
   done; sleep 3; nvidia-smi --query-gpu=memory.used --format=csv,noheader"
```

VRAM should return to ~2 MiB. If it doesn't, repeat — orphan workers can hold the CUDA context for several seconds after SIGKILL.

## 6. Pull results back

**Use TCP keepalive on the rsync SSH options.** Long transfers from vast.ai over a flaky link drop without it. Verified pattern:

```bash
rsync -az --partial \
  -e "ssh -o StrictHostKeyChecking=no \
         -o ServerAliveInterval=15 \
         -o ServerAliveCountMax=20 \
         -o TCPKeepAlive=yes -p $GPU_PORT" \
  --exclude='ckpt.pt' \
  root@$GPU_HOST:/workspace/zhaw_thesis/final_code/runs/ \
  /Users/nicolas/Desktop/Repos/zhaw_thesis/final_code/runs/

rsync -az \
  -e "ssh -o StrictHostKeyChecking=no -p $GPU_PORT" \
  root@$GPU_HOST:/workspace/zhaw_thesis/run_*.log \
  /Users/nicolas/Desktop/Repos/zhaw_thesis/final_code/
```

Render tables + figures locally (LaTeX lives only on the laptop):

```bash
cd /Users/nicolas/Desktop/Repos/zhaw_thesis
source final_code/.venv/bin/activate
thesis-report --out writing/figures/
thesis-render-plots universe-stats   --out writing/figures/universe_stats.pdf
thesis-render-plots dcc-comparison   --out writing/figures/dcc_comparison.pdf --folds 5,6,8,9,11
thesis-render-plots sharpe-forest    --out writing/figures/sharpe_forest.pdf
thesis-render-plots per-fold-qlike   --out writing/figures/per_fold_qlike_strip.pdf
thesis-render-plots block-decomp     --out writing/figures/block_decomp_bar.pdf
thesis-render-plots attention-heatmap --out writing/figures/attention_heatmap.pdf
thesis-render-plots main             --out writing/figures/   # all by-ordering panels
thesis-render-plots portfolio-scatter --table writing/figures/portfolio_master_table.csv \
                                       --out writing/figures/portfolio_scatter.pdf
```

`thesis-render-plots universe-stats` pulls the fmp32 panel from FMP via `thesis.data.fetch`. Set `FMP_API_KEY` in `.env`; no Excel dependency.

## 7. Destroy instance (stop billing)

```bash
echo y | vastai destroy instance $INSTANCE_ID
vastai show instances | head -5  # should be empty
```

## Gotchas (updated 2026-05-24)

1. **`Permission denied (publickey)` right after launch.**
   - SSH key must be registered **before** `create instance` — the container bakes `authorized_keys` at creation time. `vastai attach ssh $ID ...` on a running instance returns `success: True` but the key never lands. Fix: `vastai create ssh-key`, then destroy+recreate.
   - macOS default ed25519 key is passphrase-protected; non-interactive SSH silently fails. Fix: `ssh-add --apple-use-keychain ~/.ssh/id_ed25519` once per login session.

2. **Sweep CLI is already parallel — do NOT shard with multiple `thesis-sweep` processes.**
   `--workers N` runs N folds concurrently in one process. Running M copies of the CLI gives M×N concurrent workers and OOMs the GPU. The previous version of this runbook recommended a "3-way seed shard" — that recommendation was wrong and caused the OOM cascade documented in commit `d681773`.

3. **`thesis.cli.smoke: No module named` after fresh install.**
   The pip install ran against a half-rsync'd source tree. Always wait for rsync to finish before `pip install -e`. Verify with `ls /workspace/zhaw_thesis/final_code/src/thesis/cli/ | wc -l` (expect ≥13).

4. **H200 VRAM planning (141 GB) should target 8–10 workers by default.**
   Use this rule: start at 10 workers, then reduce to 8 if startup allocator pressure appears.

   **Exception — cells with `attn_dim ≥ 256`** (BiLSTM ablation, the `lstm_hidden=256` architecture ablation, or any future cell that doubles `lstm_hidden`): per-worker peak rises to ~9–11 GB because the LSTM gate matrices scale quadratically in hidden dim and the attention stage's QKV projections scale linearly with `attn_dim`. In this regime, drop to `--workers 6` on H200 and reduce if startup still fails. Decision rule: `attn_heads * lstm_hidden * (2 if bidirectional else 1) >= 4096`. Free fallbacks if VRAM still tightens: `THESIS_AMP=bfloat16` (halves activation memory, see gotcha 8 below for the open VechHead dtype fix), or drop `train.batch_size` from 128 → 64.

5. **Disk 30 GB is not enough for full sweep + ablation.**
   feature_cache grows by ~3–5 GB per new cfg_hash hit. With 8 ablation cells × ~3 GB it climbs to ~25 GB. Plus runs/ at ~6 GB. Use `--disk 80` at instance create.

6. **`torch.compile` needs `build-essential`.**
   The PyTorch image ships without gcc; Inductor errors with `Failed to find C compiler. Please specify via CC`. `apt-get install build-essential` before enabling `THESIS_TORCH_COMPILE=1`.

7. **`cudnn.benchmark = True` grabs all VRAM.**
   It is now env-gated by `THESIS_CUDNN_BENCHMARK=1` and defaults off. Only enable for single-worker runs; with parallel workers it OOMs at worker startup.

8. **AMP dtype mismatch in VechHead.**
   `THESIS_AMP=bfloat16` triggers `expected scalar type BFloat16 but found Float` because `M = z.new_zeros(...)` interacts with the advanced index put in `models/heads.py:28`. Fix is one line — cast on assignment. Defer enabling AMP until that lands.

9. **Killing multiprocessing children.**
   `pkill -f thesis-sweep` does not kill `python3 -c from multiprocessing.spawn ...` children. Use the loop in §5 (kill by PID). Otherwise VRAM stays pinned.

10. **`nohup` loses cwd.**
    `nohup thesis-benchmark --cfg final_code/configs/dcc_garch.yaml ...` fails with `Path '...' does not exist` if invoked without a fresh `cd`. Either use absolute paths or wrap in `bash -c 'cd /workspace/zhaw_thesis && ...'`.

11. **rsync from vast.ai drops without keepalive.**
    Long transfers (>1 min) fail with `Read from remote host: Operation timed out`. Add `ServerAliveInterval=15 ServerAliveCountMax=20 TCPKeepAlive=yes` to the rsync ssh options and use `--partial` to resume.

12. **GitHub repo is private.**
    The remote VAST box has no GitHub credentials. Rsync from local; do not try `git clone`.

13. **GPU sits idle a lot — that's normal.**
    Even with `--workers 10` the GPU averages 35–60% utilisation because each worker spends a significant fraction of per-run time in CPU-bound diagnose (matplotlib, numpy backtest, matrix metrics). Higher GPU class only helps when paired with `THESIS_AMP=bfloat16` + `THESIS_TORCH_COMPILE=1` + a diagnose-phase refactor; none of those are on the default path yet.

14. **Two SSH endpoints are advertised.**
    `ssh_host`/`ssh_port` = proxy (`ssh*.vast.ai`, works everywhere but higher latency). `public_ipaddr` + `ports['22/tcp']` = direct (faster, blocked on some networks). Prefer direct; fall back to proxy if your network blocks non-22 outbound.

15. **`cell_hash` vs `cfg_hash` registries (post-2026-05-24).**
    The narrow `cfg_hash` covers only data/features/target — so model-only ablations (`lstm_bidirectional`, `lstm_hidden`, `attn_heads`, `cnn_kernel`, `train.loss`) all collide on it and silently overwrite each other under append-only dedup. The fix promoted `cell_hash = cfg.hash()` (full architecture hash) to a first-class registry column and switched dedup to `(cell_hash, fold, seed)`. **If you pull a registry from a pre-2026-05-24 sweep,** run `python final_code/scripts/rebuild_registry.py` to backfill `cell_hash` from per-run `metrics.json` files (each run dir prefix already encodes the full hash). Without this, every report aggregator silently drops the model-only ablation cells.

16. **`thesis-smoke` default N=8 is broken with default `cnn_kernel=(5,5,5)`.**
    `spatial = N - 2*(kernel-1) = 8 - 8 = 0` → `ValueError: spatial collapses to <1`. Pass `thesis-smoke --n 12` instead. Same constraint applies to any test fixture that instantiates `CNNLSTMAttn` with N < 9.

17. **No-op ablation cells waste runs.** Verify each `oneAtATime` perturbation in `final_code/configs/ablation.yaml` is actually different from the primary default. The 2026-05-23 sweep wasted 33 runs on `attn_heads: 16` which is identical to the primary default. Compare each cell against the resolved `--base-run` cfg before launching.

## One-shot script

Wrap steps 1–7 once happy; see `scripts/run_on_vast.sh` (not yet created).
