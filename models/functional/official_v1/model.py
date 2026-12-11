"""Reviewer-specified research candidate. CPU float64, instantaneous features only."""
import torch
from torch import nn
from torch.nn.functional import softplus, one_hot

M_CPM=1e6
K_CPM=M_CPM/27565

def metadata(chromosome, biotype, tf, midpoint, log_length, B):
    # Frozen categorical vocabulary sizes; no fitted feature normalization.
    return torch.cat((tf[:,None],midpoint[:,None],log_length[:,None],
        one_hot(chromosome.long()-1,24).to(tf),one_hot(biotype.long(),B).to(tf)),dim=1)

def evidence(raw):
    out=raw.to(torch.float64).clone(); out[:,4]/=1000.; return out

class FunctionalField(nn.Module):
    def __init__(self,d,attention=True):
        super().__init__(); self.attention=attention
        self.intrinsic=nn.Sequential(nn.Linear(d,32),nn.Tanh(),nn.Linear(32,2))
        self.edge=nn.Sequential(nn.Linear(2*(d+1)+8,64),nn.Tanh())
        self.signed=nn.Linear(64,1)
        if attention: self.gate=nn.Linear(64,1)
        self.double()

    def forward(self,x,meta,src,dst,e,M=M_CPM,K=K_CPM):
        # src/dst represent exact candidate mask; no graph mutation or self-loop injection.
        # Inputs are validated before execution; do not clip solver trial states.
        u=1-x.sum()/M
        r=x/(x+K)
        psi=x.square()/(x.square()+K*K)
        rates=softplus(self.intrinsic(meta))
        beta=K*rates[:,0]; gamma=rates[:,1]
        h=torch.cat((r[:,None],meta),dim=1)
        z=self.edge(torch.cat((h[src],h[dst],e),dim=1))
        b=self.signed(z).squeeze(-1)
        a=torch.sigmoid(self.gate(z).squeeze(-1)) if self.attention else torch.ones_like(b)
        q=psi[src]*a
        P=K*torch.relu(b)*q; D=torch.relu(-b)*q
        msg=u*P-x[dst]*D
        loop=src==dst
        L=torch.zeros_like(x).index_add(0,dst[loop],msg[loop]); R=torch.zeros_like(x).index_add(0,dst[~loop],msg[~loop])
        I=u*beta-x*gamma
        return dict(F=I+L+R,I=I,L=L,R=R,b=b,a=a,P=P,D=D,msg=msg,beta=beta,gamma=gamma,u=u)
