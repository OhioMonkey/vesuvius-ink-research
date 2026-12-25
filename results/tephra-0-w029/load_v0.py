import sys,os,torch,time
sys.path.insert(0,os.path.expanduser('~/scrolls/tephra-v0-test/villa/vesuvius/src'))
import types
for n,p in (('vesuvius','vesuvius'),('vesuvius.ink_detection','vesuvius/ink_detection'),('vesuvius.ink_detection.models','vesuvius/ink_detection/models'),('vesuvius.ink_detection.data','vesuvius/ink_detection/data')):   # skip package start-up files that pull in unrelated tools
    k=types.ModuleType(n);k.__path__=[os.path.expanduser('~/scrolls/tephra-v0-test/villa/vesuvius/src/'+p)];sys.modules[n]=k
def load_v0():
    from vesuvius.ink_detection.config import InkConfig
    from vesuvius.ink_detection.models.model import make_model
    from vesuvius.ink_detection.models.checkpoint import load_checkpoint, select_inference_weights
    from pathlib import Path
    p=Path(os.path.expanduser('~/scrolls/run-01/checkpoints/ckpt_020000.pth')); pay=load_checkpoint(p); cfg=InkConfig.from_mapping(pay['config']); kind,sd=select_inference_weights(pay,source=p)
    m=make_model(cfg); r=m.load_state_dict(sd,strict=False); return m.eval(),cfg,kind,r,pay
if __name__=='__main__':
    m,cfg,kind,r,pay=load_v0(); print(kind,r,cfg.data.normalization,cfg.model.crop_size,sum(p.numel() for p in m.parameters())/1e6,'M params')
