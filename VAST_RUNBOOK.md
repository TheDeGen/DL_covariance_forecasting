# Vast.ai Runbook — Thesis Pipeline (CNN-LSTM-Attention covariance forecast)

End-to-end flow for running the `thesis-sweep` grid (Sec 3.5.5: 12 cells × 11 folds × 3 seeds = 396 runs) on a rented GPU. Single-fold `thesis-run` works the same way; just swap the command in step 5.

CLI is already authed and the local SSH key is already registered with vast.ai — skip step 0 unless you are on a fresh laptop.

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

**This pipeline is CPU-bound, not GPU-bound.** Measured on a sweep: ~30s training + ~9 min CPU diagnose phase per run (matplotlib renders + numpy backtest + matrix metrics). GPU sits at 0–35% utilisation. A more powerful GPU buys you nothing here — pick the cheapest GPU with adequate CPU instead.

What actually matters for wall time:

| Resource          | Why                                                                     |
|-------------------|-------------------------------------------------------------------------|
| **`cpu_ghz`**     | Diagnose phase is largely single-threaded matplotlib — clock dominates. |
| **`cpus` (cores)**| For parallel sweep workers (see §5 below); 16+ recommended.             |
| **RAM ≥ 64 GB**   | Multi-worker numpy cov-matrix ops + matplotlib peak memory.             |
| **GPU**           | Any modern card. Tiny model (~587K params, 26×26 cov, batch 32).        |

Defaults that have been verified to work: **RTX 6000 Ada** (~$0.45/hr) is fine; **RTX 4090** (~$0.30/hr) is the cheaper drop-in with no measured speed loss for this pipeline. Skip A100/H100 — they cost 5–8× more and finish at the same wall time because the CPU dominates.

### Standard tier (cheapest, ~8h for 396 runs, ~$4–5)

```bash
vastai search offers \
  'gpu_name in [RTX_4090,RTX_6000Ada] reliability>0.98 rentable=true num_gpus=1 \
   direct_port_count>=1 cpu_ghz>=3.5 cpu_cores>=16 cpu_ram>=64' \
  -o 'dph+' | head -10
```

Run 4–8 parallel workers (§5). Drop to `cpu_cores>=12` if 16-core offers are unavailable.

### Fast tier (more $, ~2–4h for 396 runs)

For 16–32 parallel workers, you need a beefier CPU box. AMD EPYC / Threadripper are common on Vast.ai for this profile.

```bash
# 32-core EPYC class, 128+ GB RAM, NVMe, modest GPU:
vastai search offers \
  'gpu_name in [RTX_4090,RTX_3090] reliability>0.98 rentable=true num_gpus=1 \
   direct_port_count>=1 cpu_ghz>=3.5 cpu_cores>=32 cpu_ram>=128 disk_space>=50' \
  -o 'dph+' | head -10
```

For maximum parallelism (32-way, ~2h), aim higher:

```bash
vastai search offers \
  'gpu_name in [RTX_4090,RTX_3090] reliability>0.98 rentable=true num_gpus=1 \
   direct_port_count>=1 cpu_ghz>=3.8 cpu_cores>=64 cpu_ram>=256' \
  -o 'dph+' | head -10
```

Caveats for the fast tier:
- **Sub-linear scaling past ~16 workers** is expected: `runs/registry.parquet` is `fcntl.flock`-guarded, and matplotlib temp-file I/O contends. Run a 4-worker calibration first on the new box and measure per-run time before launching the full sweep.
- **GPU is still cheap-cheap** — every worker peaks at ~3 GB VRAM during training, so a 24 GB card handles 8 workers comfortably. Skip H100/A100; they cost more and finish at the same wall time because each worker spends 95% of its time in CPU-bound diagnose.
- **More cores ≠ proportional speedup if RAM is tight.** Each worker peaks at ~6–8 GB during diagnose; 16 workers → ~128 GB. Undersize RAM and the kernel will swap or OOM.

Note the `ID` column of the row you pick.

**Measured baseline (this repo, 2026-05-04):** RTX 6000 Ada, 12 vCPUs @ 3.6 GHz, 129 GB RAM, single sweep worker → 9.6 min/run × 90 runs = ~14h, ~$6.50. With 4-way parallel workers on the same box: ~4h. Scaling to the new sweep (396 runs) on the same box at 4-way: ~16h. At 8-way on a 32-core box: ~8h. At 16–32 way on the fast tier: 2–4h.

## 2. Launch instance

```bash
OFFER_ID=<paste_id_here>
INSTANCE_ID=$(vastai create instance $OFFER_ID \
  --image pytorch/pytorch:2.5.1-cuda12.4-cudnn9-runtime \
  --disk 30 \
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

## 3. Ship repo + feature cache

Ship `final_code/feature_cache/` so the run skips FMP refetch and feature rebuild — the most expensive setup steps. Walk-forward training is GPU-bound and cheap once the cache is warm.

```bash
cd /Users/nicolas/Desktop/Repos/zhaw_thesis

rsync -avz --progress \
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
  --exclude='final_code/src/thesis.egg-info/' \
  --exclude='writing/' \
  --exclude='autoresearch-results*.tsv' \
  ./ root@$GPU_HOST:/workspace/zhaw_thesis/
```

`final_code/feature_cache/` (~1.1 GB) ships with it. `.env` (FMP_API_KEY) is **not** in `.gitignore`'s rsync exclude list above — it ships too, so the remote can refetch any missing fold. Never commit it.

Note: `writing/` is excluded — the GPU has no business compiling LaTeX. `final_code/runs/` is excluded so prior local results don't collide with the remote registry.

## 4. Install package on instance

```bash
ssh -p $GPU_PORT root@$GPU_HOST \
  "cd /workspace/zhaw_thesis && pip install --quiet -e 'final_code[dev]'"
```

The PyTorch image already has torch+CUDA; `pip install -e` adds pandas, scipy, scikit-learn, optuna, arch, pyarrow, etc. and registers the `thesis-*` console scripts.

Quick sanity check:

```bash
ssh -p $GPU_PORT root@$GPU_HOST \
  "cd /workspace/zhaw_thesis && thesis-smoke"
```

`thesis-smoke` runs a 30 s synthetic end-to-end check — if it fails, do not start the sweep.

## 5. Run the sweep (or single fold)

Detach with `nohup` so the run survives ssh disconnects. Full primary grid:

```bash
ssh -p $GPU_PORT root@$GPU_HOST \
  "cd /workspace/zhaw_thesis && \
   nohup thesis-sweep --grid final_code/configs/primary_grid.yaml \
                      --folds 1-11 --seeds 0-2 \
                      > run.log 2>&1 & \
   echo PID=\$!"
```

Single fold (e.g. for triage):

```bash
ssh -p $GPU_PORT root@$GPU_HOST \
  "cd /workspace/zhaw_thesis && \
   nohup thesis-run --cfg final_code/configs/base.yaml --fold 6 --seed 0 \
                    > run.log 2>&1 & \
   echo PID=\$!"
```

### Parallel sweep workers (linear-ish speedup up to ~16–32 workers)

The sweep CLI is sequential, but `runs/registry.parquet` is `fcntl.flock`-guarded for concurrent appends (per `final_code/README.md` design notes). Shard the (fold, seed) space across N workers — N is bounded by `cpu_cores / 2` (each worker peaks at ~1.5 cores during diagnose) and by RAM (~6–8 GB / worker).

The full sweep is 11 folds × 3 seeds = 33 (fold, seed) tuples × 12 cells = 396 runs. Pick a sharding strategy that matches your worker count:

**3-way shard (seed only)** — 132 runs each, fits 16-core boxes:

```bash
ssh -p $GPU_PORT root@$GPU_HOST "cd /workspace/zhaw_thesis && \
  nohup thesis-sweep --grid final_code/configs/primary_grid.yaml --folds 1-11 --seeds 0 > run0.log 2>&1 & \
  nohup thesis-sweep --grid final_code/configs/primary_grid.yaml --folds 1-11 --seeds 1 > run1.log 2>&1 & \
  nohup thesis-sweep --grid final_code/configs/primary_grid.yaml --folds 1-11 --seeds 2 > run2.log 2>&1 & \
  echo started 3 workers"
```

**11-way shard (fold only)** — 36 runs each, fits 32-core boxes, ~3.5h:

```bash
ssh -p $GPU_PORT root@$GPU_HOST "cd /workspace/zhaw_thesis && \
  for f in 1 2 3 4 5 6 7 8 9 10 11; do \
    nohup thesis-sweep --grid final_code/configs/primary_grid.yaml --folds \$f --seeds 0-2 > run_f\$f.log 2>&1 & \
  done; echo started 11 workers"
```

**33-way shard (fold × seed)** — 12 runs each, for 64+ core boxes, ~2h:

```bash
ssh -p $GPU_PORT root@$GPU_HOST "cd /workspace/zhaw_thesis && \
  for f in 1 2 3 4 5 6 7 8 9 10 11; do \
    for s in 0 1 2; do \
      nohup thesis-sweep --grid final_code/configs/primary_grid.yaml --folds \$f --seeds \$s > run_f\${f}_s\${s}.log 2>&1 & \
    done; \
  done; echo started 33 workers"
```

Monitor:

```bash
ssh -p $GPU_PORT root@$GPU_HOST \
  "cd /workspace/zhaw_thesis && \
   python -c 'import pandas as pd; r=pd.read_parquet(\"final_code/runs/registry.parquet\"); print(len(r), \"runs;\", r[\"run_id\"].str[:12].nunique(), \"cells\")' && \
   tail -3 run0.log run1.log run2.log run3.log"
```

Caveats:
- Inner Optuna search assumes single-process per (cfg, fold, seed). Sharding by **(fold, seed)** keeps each worker's Optuna study independent — safe.
- All workers will refetch features once on first launch unless cache is warm. Ship `final_code/feature_cache/` (step 3) to avoid simultaneous FMP fetches.
- Watch `nvidia-smi` once: if VRAM > 80% of card capacity, drop the worker count. RTX 4090 has 24 GB; ~8 workers × 3 GB peak fits easily, 16+ workers may need to be staggered.
- Disk: `runs/` grows ~3–5 MB per completed run × 396 = 1–2 GB total. The 30 GB instance disk has plenty of headroom; bump `--disk 50` for the fast tier just to be safe.
- If you see workers stalling on `flock`, the registry write is blocking. Symptom: `tail run_*.log` shows several workers paused at "writing registry" simultaneously. Mitigation: stagger worker launch by 30 s, or accept the contention — flock waits are typically <1 s.
- **Sub-linear scaling past ~16 workers** is expected (matplotlib temp-file I/O, registry flock). Run a 4-worker calibration first on the new box and measure per-run time before launching the full sweep.

Tail progress:

```bash
ssh -p $GPU_PORT root@$GPU_HOST "tail -f /workspace/zhaw_thesis/run.log"
```

Or poll registry growth without holding ssh open:

```bash
watch -n 300 "ssh -p $GPU_PORT root@$GPU_HOST \
  'cd /workspace/zhaw_thesis && python -c \"import pandas as pd; \
   r=pd.read_parquet(\\\"final_code/runs/registry.parquet\\\"); print(len(r), r.tail(3))\"'"
```

## 6. Pull results back

The registry + per-run diagnostics are what you want. Skip checkpoints (`ckpt.pt`) unless you intend to resume training locally — they bloat the transfer.

```bash
rsync -avz --progress \
  -e "ssh -p $GPU_PORT" \
  --exclude='ckpt.pt' \
  root@$GPU_HOST:/workspace/zhaw_thesis/final_code/runs/ \
  /Users/nicolas/Desktop/Repos/zhaw_thesis/final_code/runs/

rsync -avz -e "ssh -p $GPU_PORT" \
  root@$GPU_HOST:/workspace/zhaw_thesis/run.log \
  /Users/nicolas/Desktop/Repos/zhaw_thesis/
```

If the remote feature cache rebuilt (e.g. you bumped `cache_version`) and you want it locally:

```bash
rsync -avz -e "ssh -p $GPU_PORT" \
  root@$GPU_HOST:/workspace/zhaw_thesis/final_code/feature_cache/ \
  /Users/nicolas/Desktop/Repos/zhaw_thesis/final_code/feature_cache/
```

Render tables + figures for Section 4 locally (LaTeX lives only on the laptop):

```bash
cd /Users/nicolas/Desktop/Repos/zhaw_thesis
thesis-report --out writing/figures/
```

## 7. Destroy instance (stop billing)

```bash
vastai destroy instance $INSTANCE_ID
```

Verify gone:

```bash
vastai show instances
```

## Gotchas

1. **`Permission denied (publickey)` right after launch.**
   Two independent causes:
   - SSH key must be registered **before** `create instance` — the container bakes `authorized_keys` at creation time. `vastai attach ssh $ID ...` on a running instance returns `success: True` but the key never lands. Fix: `vastai create ssh-key`, then destroy+recreate.
   - macOS default ed25519 key is passphrase-protected; non-interactive SSH silently fails (`read_passphrase: can't open /dev/tty`). Fix: `ssh-add --apple-use-keychain ~/.ssh/id_ed25519` once per login session.
   Verify: `ssh -v ... 2>&1 | grep "Server accepts key"` then a successful auth line.

2. **`execute` command rejected on running instance.**
   `vastai execute ID "..."` only works on *stopped* instances. For running ones, use `ssh`.

3. **Two SSH endpoints are advertised.**
   `ssh_host`/`ssh_port` = proxy (`ssh*.vast.ai`, works everywhere but higher latency). `public_ipaddr` + `ports['22/tcp']` = direct (faster, blocked on some networks). Prefer direct; fall back to proxy if your network blocks non-22 outbound.

4. **`vastai copy` vs `rsync`.**
   `vastai copy` works without SSH but has no `--exclude`, no resume, no delta. For repos use rsync.

5. **Image choice.**
   `pytorch/pytorch:2.5.1-cuda12.4-cudnn9-runtime` matches `torch>=2.3` in `pyproject.toml`. The `-devel` variant adds 2 GB for `nvcc` — not needed.

6. **Disk sizing.**
   30 GB is comfortable: ~5 GB image + ~50 MB repo + ~1.1 GB feature cache + headroom for `final_code/runs/` (one full grid ≈ 1–2 GB of diagnostics + checkpoints). No HuggingFace download in this pipeline.

7. **Registry collisions.**
   `final_code/runs/registry.parquet` is `fcntl.flock`-guarded for parallel workers, but if you ship a non-empty local `runs/` to the remote you will *append* to it, not overwrite. The rsync in step 3 excludes `final_code/runs/` for that reason — keep it that way.

8. **`.env` on remote.**
   FMP_API_KEY is needed only if a fold's feature cache is missing — i.e. the cache was warm locally. Confirm with `ls final_code/feature_cache/` before launching to skip a 30 min refetch.

9. **`writing/` is excluded from rsync.**
   The GPU does not need LaTeX. Render `thesis-report` outputs locally in step 6 after pulling `runs/` back.

10. **GPU sits idle most of the time — this is normal.**
    Per-run breakdown: ~10–30s training (GPU 35–50%), then ~9 min CPU diagnose (GPU 0%, single CPU core pegged at 99%). Vast dashboard will show low GPU utilisation. Do not interpret as a bug or a misconfigured run; it is matplotlib + numpy post-processing. The implication for instance choice is in §1: spend the budget on CPU clock + cores, not on a beefier GPU. To actually use the GPU more, run parallel sweep workers (§5).

11. **`run.log` looks frozen for minutes at a time.**
    The diagnose phase emits no per-step log lines — only one summary line per run. Between successive `done run_id=...` lines you will see 4–5 min of silence followed by the next run's training output. Verify liveness with `ps -ef | grep run_one` and registry row count, not with `tail -f`.

## One-shot script

Wrap steps 1–7 once happy; see `scripts/run_on_vast.sh` (not yet created).
