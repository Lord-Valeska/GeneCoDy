#!/usr/bin/env python3
"""Archive the locked E113 source pair and reproduce the G02 exact reconciliation."""
import shutil,json,csv
from pathlib import Path
import g02
from build_subgraph import sha,require
GTF='Homo_sapiens.GRCh38.113.gtf.gz'; TSV='genes_e113.tsv.gz'
PINS={GTF:'62f1709b40e083ce9d4cdc64a86b5ffec2c5d5371434bb7095c74dc89079c466',TSV:'bc58d7aed9f89f7ebc08251237e04e8e860f1a12658100f0e413733e273f19fb','chrom.sizes':'4dbf90ea764f59b59aea0ab218efe35df77431325dc2fae2a3f85fe92791a71f'}
def read_chrom_sizes(path):
    """Read the exact headered TSV format produced by G02, without changing source bytes."""
    cs={}
    with Path(path).open(encoding='utf-8',newline='') as f:
        rows=csv.reader(f,delimiter='\t')
        require(next(rows,None)==['chrom','length_bp'],'chrom.sizes header: expected chrom\tlength_bp')
        for lineno,row in enumerate(rows,2):
            require(len(row)==2,f'chrom.sizes line {lineno}: expected two fields')
            k,v=row
            require(k in g02.CHROMS and k not in cs,f'chrom.sizes line {lineno}: unexpected or duplicate chromosome {k}')
            require(v.isascii() and v.isdecimal() and int(v)>0,f'chrom.sizes line {lineno}: invalid length {v!r}')
            cs[k]=int(v)
    require(set(cs)==set(g02.CHROMS),'chrom.sizes missing primary chromosomes: '+str(sorted(set(g02.CHROMS)-set(cs))))
    require(all(cs[k]==v for k,v in {'chr1':248956422,'chrX':156040895,'chrY':57227415,'chrM':16569}.items()),'chrom.sizes GRCh38 sentinel mismatch')
    return cs

def archive(gtf,tsv,sizes,out,genes):
    for p,n in [(gtf,GTF),(tsv,TSV),(sizes,'chrom.sizes')]:require(sha(p)==PINS[n],'E113 source pin '+str(p))
    out.mkdir();
    for p,n in [(gtf,GTF),(tsv,TSV),(sizes,'chrom.sizes')]:shutil.copyfile(p,out/n);require(sha(out/n)==PINS[n],'copy pin '+n)
    cs=read_chrom_sizes(out/'chrom.sizes')
    a,details=g02.gtf(out/GTF,cs);b=g02.tsv113(out/TSV,cs);u,v=g02.unique(a),g02.unique(b)
    require(len(a)==len(b)==len(u)==len(v)==78724 and u==v,'G02 full E113 reconciliation');require(any('GRCh38.p14' in x for x in details['headers']),'assembly header')
    with open(genes,newline='') as f:
        for r in csv.DictReader(f,delimiter='\t'):
            x=u[r['gene_id']];require(x[:4]==(r['chrom'],int(r['start0']),int(r['end0']),r['strand']) and x[4]==r['symbol'],'selected annotation '+r['gene_id'])
    g02.table(out/'genes_e113_primary_0based.tsv',['gene_id','chrom','start0','end0','strand','symbol','biotype','version'],([k,*u[k]] for k in sorted(u)))
    for n in ['archive_annotation.py','g02.py','g01_reference.py','build_subgraph.py']:shutil.copyfile(Path(__file__).parent/n,out/n)
    manifest={'annotation':'Ensembl 113','assembly':'GRCh38.p14','coordinate_convention':'0-based half-open in normalized table, original source files unchanged','primary_chromosomes':g02.CHROMS,'unique_primary_genes':len(u),'source_paths':{GTF:str(gtf),TSV:str(tsv),'chrom.sizes':str(sizes)},'gtf_details':details,'files':{p.name:{'sha256':sha(p),'bytes':p.stat().st_size} for p in sorted(out.iterdir())}}
    (out/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');return manifest
