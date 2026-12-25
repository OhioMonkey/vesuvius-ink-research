cd /root/v0; export HOME=/root PIP_BREAK_SYSTEM_PACKAGES=1 OMP_NUM_THREADS=2
sed -i 's#~/scrolls/tephra-v0-test/#/root/v0/#; s#~/scrolls/run-01/checkpoints/#/root/v0/#' load_v0.py
sed -i 's#~/scrolls/tephra-v1/labels/#/root/newlabels/#' score_w029.py get_w029.py
sed -i 's#"mps"#"cuda"#g; s#torch.mps.set_per_process_memory_fraction(0.5);##; s#torch.mps.empty_cache()#None#; s#torch.mps.driver_allocated_memory()#torch.cuda.memory_allocated()#' score_w029.py
nice -n 19 pip install -q --no-deps einops pyyaml timm torchvision==0.23.0 huggingface_hub tqdm
for i in 1 2 3 4 5 6; do m=$(CUDA_VISIBLE_DEVICES= nice -n 19 python load_v0.py 2>&1 | sed -n "s/.*No module named '\([a-zA-Z0-9_]*\).*/\1/p" | tail -1); [ -z "$m" ] && break; pip install -q --no-deps "$m"; done
CUDA_VISIBLE_DEVICES= nice -n 19 python load_v0.py 2>&1 | tail -1 | cut -c1-120
nice -n 19 python get_w029.py; echo READY
until [ -f /root/runs/ALL_DONE ] || [ -f /root/runs/STOP.txt ]; do sleep 5; done
[ -f /root/runs/ALL_DONE ] && { for k in v0-forward v0-reverse; do python score_w029.py $k 2>&1 | tail -1; done; }
echo V0 FINISHED
