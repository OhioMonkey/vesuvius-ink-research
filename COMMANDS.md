# Commands

Commands run for this project, oldest first. Runpod actions made through its Claude Code plugin are listed by tool name. Keys are never shown.

## 2026-12-23: planning (on the Mac)

Runpod, all read-only:

```
list-pods
get-balance
get-gpu-type   "NVIDIA RTX A4500"                 include=AVAILABILITY product=POD
get-gpu-type   "NVIDIA RTX 4000 Ada Generation"   include=AVAILABILITY product=POD
list-gpu-types include=AVAILABILITY product=POD   cloud=COMMUNITY
list-gpu-types include=AVAILABILITY product=POD   cloud=SECURE
list-public-templates search=pytorch
get-ssh-keys
search-docs    "Pod container disk storage price per GB per month, on-demand running pod"
```

Shell (the tutorial was then converted to text to read it):

```bash
curl -sL https://scrollprize.org/tutorial5 -o t5.html
git ls-remote https://github.com/ScrollPrize/villa.git HEAD
# 61a1a0bdab1d43d57ea4982777254d52e16b697d
```

Repo setup:

```bash
git init -b main
git config core.hooksPath .githooks
git add -A && git commit
gh repo create vesuvius-ink-research --private --source=. --push
```

## 2026-12-23: Pod and install

Runpod:

```
get-gpu-type "NVIDIA RTX A5000" include=AVAILABILITY product=POD
create-pod   name=vesuvius-run-01 image=runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404
             cloud=SECURE gpu="NVIDIA RTX A5000" x1 minCudaVersion=12.8 disk=100
             ports=22/tcp startSsh=true startJupyter=false env PUBLIC_KEY=<Mac public key>
get-pod      u1ld143ea9gw2o
```

On the Mac (`scripts/pod.sh` runs a command on the Pod over SSH):

```bash
scp scripts/*.sh vpod:/root/scripts/
scp configs/*.json vpod:/root/villa/vesuvius/configs/
```

On the Pod:

```bash
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
tmux new-session -d -s setup    "bash /root/scripts/01_setup_pod.sh > /root/logs/01_setup.log 2>&1"       # failed: no SQLite3
tmux new-session -d -s download "bash /root/scripts/02_download_segment.sh > /root/logs/02_download.log 2>&1"
mv /root/logs/01_setup.log /root/logs/01_setup_failed_attempt1.log
tmux new-session -d -s setup    "bash /root/scripts/01_setup_pod.sh > /root/logs/01_setup.log 2>&1"       # with system libraries
```

Smaller look-around commands (`ls`, `grep`, `tail`, `du`) were used to read the villa code and check progress.

Retry after running out of memory (on the Pod):

```bash
find /root/ink-dataset -type f -size 0 -delete
CMAKE_BUILD_PARALLEL_LEVEL=6 UV_CONCURRENT_BUILDS=1 MAKEFLAGS=-j6   # set inside 01_setup_pod.sh
tmux new-session -d -s setup    "bash /root/scripts/01_setup_pod.sh > /root/logs/01_setup.log 2>&1"
tmux new-session -d -s download "bash /root/scripts/02_download_segment.sh > /root/logs/02_download.log 2>&1"
tmux new-session -d -s speed    "bash /root/scripts/03_speed_test.sh > /root/logs/03_speed.log 2>&1"      # starts when both finish
```

Third install failure, retry (on the Pod):

```bash
rm -rf /root/villa/vc_reader/build/cp314-cp314-linux_x86_64
export CUDAARCHS=86    # set inside 01_setup_pod.sh
tmux new-session -d -s setup "bash /root/scripts/01_setup_pod.sh > /root/logs/01_setup.log 2>&1"
```

On the Mac, replacing the earlier wait loop:

```bash
scripts/setup_watch.sh 22:15
```

Checking the segment's real size (on the Mac):

```bash
python3 scripts/list_remote.py remote.tsv      # 147785 files, 92.02 GB
scripts/download_watch.sh 22:15
```

Switching to the needed files only (on the Mac):

```bash
curl -sL https://huggingface.co/buckets/scrollprize/datasets/resolve/ink/phercparis4/w00_20231016151002/w00_20231016151002_supervision_mask.tif -o mask.tif
uv run --no-project --with numpy --with tifffile --with imagecodecs python scripts/make_manifest.py remote.tsv mask.tif ~/scrolls/run-01/manifests
scripts/setup_watch.sh 22:15     # install limit, fetch, chunk check, speed test
```

On the Pod:

```bash
tmux kill-session -t download
tmux new-session -d -s fetch "uvx --from huggingface_hub python /root/scripts/fetch_manifest.py /root/manifests/train.tsv /root/manifests/roi.tsv > /root/logs/02b_fetch.log 2>&1"
tmux kill-session -t setup       # too slow
tmux new-session -d -s setup "bash /root/scripts/01_setup_pod.sh > /root/logs/01_setup.log 2>&1"
```

Chunk check, speed test and training (on the Pod):

```bash
uv run --no-sync python /root/scripts/check_patches.py configs/ink_tutorial.json /root/manifests/remote.tsv
tmux new-session -d -s speed "bash /root/scripts/03_speed_test.sh > /root/logs/03_speed.log 2>&1"
tmux new-session -d -s train "bash /root/scripts/04_train.sh > /root/logs/04_train.log 2>&1"
```

Saving the build and watching (on the Mac):

```bash
rsync -a vpod:/root/build-cache/ ~/scrolls/build-cache/villa-61a1a0b/
scripts/train_watch.sh 5000
```

## 2026-12-24: predictions and shutdown

```bash
# on the Mac
scripts/train_watch.sh 10000; scripts/train_watch.sh 15000; scripts/finish_watch.sh
uv run --no-project --with numpy --with tifffile --with imagecodecs --with pillow python scripts/make_images.py ~/scrolls/run-01 <folder with ink.tif and mask.tif> ~/scrolls/run-01/previews
shasum -a 256 -c POD_SHA256SUMS
# on the Pod, in tmux
uvx --from huggingface_hub python /root/scripts/fetch_manifest.py /root/manifests/level3.tsv /root/manifests/roi.tsv && bash /root/scripts/05_predict.sh
```

Runpod: `delete-pod u1ld143ea9gw2o`, `list-pods` (none), `get-balance` ($8.60).

## 2026-12-24: step 1 preparation, on the Mac

```bash
cd ~/scrolls/step-01   # ink-swarm cloned here at commit 0adb666f1f6d079c74b36a5440538e144258cd18
uv venv --python 3.12 venv
uv pip install --python venv/bin/python torch numpy "zarr<3" "numcodecs<0.16" scipy pillow requests safetensors tifffile imagecodecs
curl -sSL -o argus-v3.pth https://huggingface.co/ruiconte/argus-v3/resolve/main/argus-v3.pth && shasum -a 256 argus-v3.pth
cd ink-swarm
INK_DATA=~/scrolls/step-01/data ../venv/bin/python prep_1447.py w058 w060
INK_DATA=~/scrolls/step-01/data ../venv/bin/python ../time_check.py   # copy in scripts/step1_time_check.py
```

Step 1 scoring, inside `~/scrolls/step-01/ink-swarm`:

```bash
INK_DATA=~/scrolls/step-01/data caffeinate -i ../venv/bin/python -u ~/claude-tasks/vesuvius-ink-research/scripts/step1_score.py ../argus-v3.pth ../results
```

## 2026-12-24: step 2 Pod

```
create-pod name=vesuvius-step-02 image=runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404 cloud=SECURE
           gpu="NVIDIA RTX PRO 4000 Blackwell" x1 minCudaVersion=12.8 disk=50 ports=22/tcp startSsh=true stopAt=2026-12-25T13:00:00Z
bash /root/scripts/step2_setup.sh      # on the Pod, in tmux
```

```
python step2_tiny_test.py $ARGS; python step2_check_old.py; python step2_run.py $ARGS     # on the Pod, in ink-swarm, in tmux
ARGS="--weights /root/argus-v3.pth --letters /root/letters --out /root/runs --price 0.577 --pod_start 1798144675 --limit 10"
scripts/step2_copy.sh                                                                    # on the Mac
```

Step 2 finish, on the Mac:

```bash
# final rsync, then sha256 of all 282 files on both sides, compared with diff
~/scrolls/step-01/venv/bin/python scripts/step2_analyse.py ~/scrolls/step-02/runs configs/step-02 ~/scrolls/step-01/data ~/scrolls/step-02/analysis/results.json
~/scrolls/step-01/venv/bin/python scripts/step2_report.py ~/scrolls/step-02/runs configs/step-02 ~/scrolls/step-01/data results/step-02
```

Runpod: `delete-pod 5diaq9312tf167`, `list-pods` (none), `get-balance` ($27.3194).

## Tephra v1 stage 1 (2026-12-24)

```
list-pods (none), get-balance ($27.2969)
create-pod gpu="NVIDIA RTX A5000" ...            # refused: sold out
create-pod name=tephra-v1-stage-1 image=runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404 cloud=SECURE
           gpu="NVIDIA RTX PRO 4000 Blackwell" x1 minCudaVersion=12.8 disk=70 ports=22/tcp startSsh=true stopAt=2026-12-25T04:28:00Z
exec-pod: put the Mac's public key in /root/.ssh/authorized_keys   # the account has no saved key, so the first login failed
pod.sh: tar labels -> /root/newlabels; copy tephra1_run.py and tephra1_setup.sh -> /root/scripts
tmux setup: bash /root/scripts/tephra1_setup.sh > /root/setup.log
```

### Training, copying and finishing (2026-12-24)

```
on the Pod: bash /root/scripts/tephra1_old_parallel.sh          # six old scrolls side by side
on the Pod: tephra1_run.py: tiny test, six runs, averages, scoring > /root/train.log
bash scripts/tephra1_copy.sh                                   # on the Mac, every 5 minutes
tmux v0: bash /root/v0/go.sh                                   # Tephra v0 on w029, after training
sha256sum on the Pod and shasum -a 256 on the Mac              # 45 of 45 the same
python scripts/tephra1_analyse.py ~/scrolls/tephra-v1/runs configs/step-02 ~/scrolls/step-01/data results/tephra-1/analysis.json
python scripts/tephra1_ranges.py results/tephra-1/ranges_afterwards.json <same arguments>   # afterwards, extra
python score_w029.py report                                    # in ~/scrolls/tephra-v0-test
delete-pod qf0zxmevbmjqca; list-pods (none); get-balance ($25.8101)
```

## 2026-12-24: step 3 Pod

```
list-pods (none), get-balance ($25.8094)
create-pod gpu="NVIDIA RTX A5000" ...            # refused: sold out
create-pod name=vesuvius-step-03 image=runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404 cloud=SECURE
           gpu="NVIDIA RTX PRO 4000 Blackwell" x1 minCudaVersion=12.8 disk=50 persistent /workspace 20 GB ports=22/tcp
           env PUBLIC_KEY=<Mac public key> stopAt=2026-12-25T12:25:00Z
rsync -rlt configs/step-02 configs/step-03 -> /workspace/configs; scripts/step3_* -> /workspace/scripts; the four cut pages -> /root/data
tmux setup: bash /workspace/scripts/step3_setup.sh > /workspace/runs/setup.log
tmux tiny:  bash /workspace/scripts/step3_start.sh step3_tiny_test.py 0.58 1798171064 1798201500
tmux run:   bash /workspace/scripts/step3_start.sh step3_run.py 0.58 1798171064 1798201500
caffeinate -i bash scripts/step3_copy.sh > ~/scrolls/step-03/copy.log     # on the Mac
```

Step 3 finish, on the Mac (2026-12-25):

```bash
# final rsync, then sha256 of all 402 files on both sides, compared with diff
~/scrolls/step-01/venv/bin/python scripts/step3_check_files.py ~/scrolls/step-03/runs configs/step-03
~/scrolls/step-01/venv/bin/python scripts/step3_analyse.py ~/scrolls/step-03/runs configs/step-03 ~/scrolls/step-03/data ~/scrolls/step-03/analysis/results.json
```

Runpod: `delete-pod um0guv6sh5bfjf`, `list-pods` (none), `get-balance` ($21.8782).
