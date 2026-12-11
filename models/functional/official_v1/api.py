"""Official initial functional vector field; reference operator is unchanged."""
import torch
from torch import nn
from .model import FunctionalField,M_CPM,K_CPM
from .inputs import FunctionalInputs,need
class BoundFunctionalField(nn.Module):
    """Static data buffers are nonpersistent; reconstruct only from pinned inputs."""
    def __init__(self,inputs,attention=True):
        super().__init__()
        need(type(attention) is bool,'attention flag')
        self.field=FunctionalField(inputs.meta.shape[1],attention=attention)
        for name in ('meta','src','dst','e'):
            self.register_buffer(name,getattr(inputs,name).detach().clone(),persistent=False)
    def components(self,x):
        # Legal initial states checked explicitly, not solver-internal trial states.
        need(x.ndim==1 and x.shape[0]==self.meta.shape[0] and x.dtype==self.meta.dtype and x.device==self.meta.device,'state axes/dtype/device')
        return self.field(x,self.meta,self.src,self.dst,self.e,M_CPM,K_CPM)
    def forward(self,s,x):return self.components(x)['F']
    def validate_initial(self,x):
        need(x.ndim==1 and x.shape[0]==self.meta.shape[0] and x.dtype==self.meta.dtype and x.device==self.meta.device,'initial state axes/dtype/device')
        need(torch.isfinite(x).all() and (x>=0).all() and x.sum()<=M_CPM,'initial state domain')
        return x

def load_functional(repo,attention=True):
    inputs=FunctionalInputs(repo);return inputs,BoundFunctionalField(inputs,attention)
