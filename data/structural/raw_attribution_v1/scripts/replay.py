#!/usr/bin/env python3
"""Optional contiguous replay into a fresh external directory, never production writes."""
import argparse,shutil
from pathlib import Path
import h5py,numpy as np
import build_cache as b
import backbone as bb
P=Path(__file__).resolve().parent
ARCH=P.parent

def main():
    a=argparse.ArgumentParser();a.add_argument('--out',required=True,type=Path);o=a.parse_args().out.resolve();b.need(not o.exists() and not o.is_relative_to(ARCH.parents[2]),'fresh output outside repository required');b.need(o.parent.is_dir() and shutil.disk_usage(o.parent).free>=6*1024**3,'working storage');
    m=b.json.loads((ARCH/'archive_manifest.json').read_text());b.need(m['status']=='ACTIVE_CONTIGUOUS_OBSERVATIONS_INSTALLED','active archive required')
    for n,r in m['files'].items():
        q=ARCH/n;b.need(q.is_file() and q.resolve()==q.absolute() and q.stat().st_size==r['bytes'] and b.sha(q)==r['sha256'],'archive integrity '+n)
    genes=b.rows(P/'genes.tsv');lengths={r['chrom']:int(r['length_bp']) for r in b.rows(P/'chrom.sizes') if r['chrom'] in b.CHRS};g=b.Geometry(genes,{c:lengths[c] for c in b.CHRS});b.need((g.n,len(g.coarse),g.s,len(g.atom_rows))==(9756,6864,9807,10188),'geometry counts')
    o.mkdir();masks=b.read_masks()
    for res,coarse in [('500k',False),('1Mb',True)]:b.write_tsv(o/f'nodes_{res}.tsv',g.node_table(coarse,masks))
    b.write_tsv(o/'atoms.tsv',[{'chrom':c,'start0':x,'end0':y,'signature_id':int(s)} for (c,x,y),s in zip(g.atom_rows,g.atom_sig)])
    b.write_tsv(o/'signatures.tsv',[{'signature_id':i,'members':','.join(map(str,v))} for i,v in enumerate(g.signatures)])
    b.write_tsv(o/'parent.tsv',[{'node500':i,'node1M':int(v)} for i,v in enumerate(g.parent)])
    obs=ARCH/'observations_v1';official=b.rows(obs/'cell_axis.tsv');shutil.copyfile(obs/'cell_axis.tsv',o/'cell_axis.tsv');(o/'backbone').mkdir();bb.geometry(o,P/'chrom.sizes',P/'genes.tsv',o/'backbone')
    with h5py.File(obs/'observations.h5','r') as h:
        b.need(h.attrs['schema']=='GeneCoDy_G05C1_R1_contiguous_signature_counts_v1' and [x.decode() for x in h['cell_ids'][:]]==[r['author_cell_id'] for r in official] and np.array_equal(h['chrom_offsets'][:],g.offset),'active cell and coordinate axis');acc=h['accounting'][:]
    result=b.build(g,official,acc,o,ARCH/'raw_endpoints_v1/spool');b.dump(o/'replay_summary.json',result)
    # Compare scientific dataset values, not incidental HDF5 serialization bytes.
    with h5py.File(obs/'observations.h5','r') as x,h5py.File(o/'observations.h5','r') as y:
        def names(h):
            out=[];h.visititems(lambda n,v:out.append(n) if isinstance(v,h5py.Dataset) else None);return out
        b.need(names(x)==names(y),'dataset set mismatch')
        for n in names(x):b.need(np.array_equal(x[n][...],y[n][...]),'dataset mismatch '+n)
    print('CONTIGUOUS_REPLAY_DATASET_VALUES_PASS')
if __name__=='__main__':main()
