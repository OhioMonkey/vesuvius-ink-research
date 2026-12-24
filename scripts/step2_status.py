"""On the Mac: rewrites only the "Runs (CodeBot)" section of STATUS.md. usage: step2_status.py NOW NEXT BLOCKED SPENT ("|" separates bullets)"""
import sys, re, datetime
s = open("STATUS.md").read(); h = "## Runs (CodeBot)"; a, b = s.split(h); m = re.search(r"\n## ", b); tail = b[m.start():] if m else ""
now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M"); part = "".join(f"\n### {t}\n" + "".join(f"- {x.strip()}\n" for x in v.split("|")) for t, v in zip(("Now", "Next", "Blocked", "Spent"), sys.argv[1:5]))
open("STATUS.md", "w").write(f"{a}{h}\n\n**Updated:** {now} Pacific\n{part}{tail}")
