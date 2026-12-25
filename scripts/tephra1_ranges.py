"""Afterwards, not part of the locked rule: 95% range of each gain over the same 1,000 letter redraws. Run from the repo root. usage: tephra1_ranges.py DEST.json + the same arguments as tephra1_analyse.py"""
import sys,os
dest=sys.argv.pop(1)
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open("scripts/tephra1_analyse.py").read())
r={}
for x,y in (("new_averaged","original"),("control_averaged","original"),("new_averaged","control_averaged"),("extra_new_averaged_half_argus","original")):
    d=boot[x]-boot[y]; r[f"{x} minus {y}"]=dict(gain=round(m[x]["auc"]-m[y]["auc"],5),low=round(float(np.quantile(d,.025)),5),high=round(float(np.quantile(d,.975)),5),above_zero=float((d>0).mean()),false_ink_change=round(m[x]["false_ink"]-m[y]["false_ink"],4))
print(json.dumps(r,indent=1)); json.dump(r,open(dest,"w"),indent=1)
