import h5py
import numpy as np
import re
def need(b,m):
    if not b: raise RuntimeError(m)
def decode(d):
    """Decode complete string columns, including AnnData nullable strings.

    Missing identifiers and unknown/ambiguous encodings are blockers; no fill,
    dropping, remapping or alteration of input files is permitted.
    """
    name=d.name
    if isinstance(d,h5py.Group):
        keys=set(d.keys())
        if keys=={'codes','categories'}:
            c=d['codes'][:]; cats=d['categories'][:]
            need(c.ndim==1 and cats.ndim==1 and np.issubdtype(c.dtype,np.integer),'categorical schema '+name)
            need(np.all((c>=0)&(c<len(cats))),'missing/out-of-range category '+name)
            v=cats[c]
        elif keys=={'mask','values'}:
            mask=d['mask'][:];v=d['values'][:]
            need(mask.ndim==1 and v.ndim==1 and mask.shape==v.shape and mask.dtype==np.dtype(bool),'nullable-string schema '+name)
            need(not np.any(mask),'missing nullable string '+name)
        else:
            raise RuntimeError('unsupported string group '+name+': '+str(sorted(keys)))
    else:
        v=d[:]
    need(v.ndim==1,'string column shape '+name)
    need(all(isinstance(x,(bytes,str)) for x in v),'non-string identifier '+name)
    return [x.decode('utf-8') if isinstance(x,bytes) else x for x in v]
def stable(s):
    m=re.fullmatch(r'(ENSG\d+)(?:\.\d+)?',s);need(m is not None,'invalid Ensembl ID '+s);return m.group(1)
