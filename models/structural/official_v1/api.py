"""Fixed M3 public interface. Targets never enter inference."""
import torch
from .core import System, attach_encoder, predict, objective, need

def build(meta, *, block=256, recompute=True):
    """meta=(node_meta, chromosome, midpoint_bp, backbone)."""
    return attach_encoder(System(meta,64,True,block=block,recompute=recompute))

def trajectory(system, context, times, substeps=None):
    need(len(context)==3 and len(times)==6 and (substeps is None or (type(substeps)==int and substeps>0)),'M3 interface')
    return predict(system,context,times[:3],times[3:],substeps)

def observation_loss(system, context, times, targets):
    need(len(targets)==6,'six supervision targets')
    states=trajectory(system,context,times)
    kl=torch.stack([objective(system.field,z,t) for z,t in zip(states,targets)])
    return kl,kl.mean()
