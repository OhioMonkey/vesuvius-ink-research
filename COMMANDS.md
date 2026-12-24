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
