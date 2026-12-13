"""FP32 zero-state anchor verification only; no model changes."""
import math
import torch

def anchor_metrics(x, h, k, n, need):
    # h is the components result evaluated at (x,0); k at (0,z).
    H, delta, K = h['H'], h['delta'], k['K']
    need(H.dtype == delta.dtype == K.dtype == torch.float32, 'anchor dtype')
    need(H.shape == x.shape == (n,) and delta.shape == (n,2) and K.ndim == 2 and K.shape[1] == 128, 'anchor axes')
    need(all(torch.isfinite(v).all() for v in (H,delta,K,h['A'],h['B'],h['u'],x)), 'anchor finite')
    need((h['A']>=0).all() and (h['B']>=0).all() and (h['u']>=0).all() and (x>=0).all(), 'anchor gross rates')
    eps = torch.finfo(torch.float32).eps
    # Absolute tolerance for dimensionless modulation; relative to unit scale.
    tol_delta = eps
    gross = h['u'].double()*h['A'].double() + x.double()*h['B'].double()
    # Exact analytical bound |H_i| <= gross_i expm1(tol_delta),
    # with a small relative FP32 arithmetic margin.
    bound = gross * math.expm1(tol_delta) * (1+8*eps)
    abs_h = H.double().abs()
    ratio = torch.where(gross>0, abs_h/gross, torch.zeros_like(gross))
    result = dict(delta_max=float(delta.abs().max()), H_max=float(abs_h.max()),
                  H_nonzero=int(H.count_nonzero()), H_gross_relative_max=float(ratio.max()),
                  H_bound_max=float(bound.max()), K_max=float(K.abs().max()),
                  K_nonzero=int(K.count_nonzero()), K_region_nonzero=int(K[n:].count_nonzero()),
                  delta_tolerance=tol_delta, gross_relative_tolerance=math.expm1(tol_delta)*(1+8*eps))
    result['pass_delta'] = result['delta_max'] <= tol_delta
    result['pass_H'] = bool((abs_h<=bound).all())
    result['pass_K'] = result['K_nonzero']==0
    return result
