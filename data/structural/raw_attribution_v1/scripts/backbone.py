#!/usr/bin/env python3
"""Geometry-only candidate backbone; integer half memberships and quarter transfer."""
import csv, hashlib, json, re, sys, subprocess, zipfile
from pathlib import Path
from collections import defaultdict, Counter
P=Path(__file__).resolve().parent

def require(ok,msg):
    if not ok: raise ValueError(msg)
def sha(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(2**20),b''): h.update(b)
    return h.hexdigest()
def verify(p,d):
    require(bool(re.fullmatch('[0-9a-f]{64}',d)),f'invalid pin {p}: {d}')
    require(p.is_file() and p.resolve()==p.absolute(),f'not regular independent path: {p}')
    actual=sha(p); require(actual==d,f'hash {p}: expected {d}, actual {actual}')
def read(p):
    with p.open(newline='') as f:return list(csv.DictReader(f,delimiter='\t'))
def write(p,fields,rows):
    with p.open('w',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n'); w.writerow(fields); w.writerows(rows)
def transfer(a,b):
    # a,b sorted unique member tuples; no transfer for same memberships.
    require(len(a) in (1,2) and len(b) in (1,2),'unsupported membership')
    aa={i:2//len(a) for i in a}; bb={i:2//len(b) for i in b}
    retain={i:min(aa.get(i,0),bb.get(i,0)) for i in aa.keys()|bb.keys()}
    left={i:aa[i]-retain[i] for i in a if aa[i]>retain[i]}
    right={i:bb[i]-retain[i] for i in b if bb[i]>retain[i]}
    r=sum(left.values()); require(r==sum(right.values()),'residual mismatch')
    out=[]
    for i,u in sorted(left.items()):
        for j,v in sorted(right.items()):
            q,rem=divmod(2*u*v,r);require(not rem and i!=j,'nonintegral or diagonal')
            out.append((i,j,q))
    require(sum(q for i,j,q in out)==2*r,'transfer mass mismatch')
    return out

def geometry(obs,chromfile,genesfile,out):
    chroms={r['chrom']:int(r['length_bp']) for r in read(chromfile) if r['chrom']!='chrM'}
    require(list(chroms)==[f'chr{i}' for i in range(1,23)]+['chrX','chrY'],'chromosome axis')
    sig={int(r['signature_id']):tuple(map(int,r['members'].split(','))) for r in read(obs/'signatures.tsv')}
    require(len(sig)==9807 and all(tuple(sorted(set(v)))==v and len(v) in (1,2) for v in sig.values()),'signature axis')
    genes=read(genesfile); require(len(genes)==2000 and len({g['gene_id'] for g in genes})==2000,'gene axis')
    ns={r:read(obs/f'nodes_{r}.tsv') for r in ('500k','1Mb')}
    parent={int(r['node500']):int(r['node1M']) for r in read(obs/'parent.tsv')}
    for res,nodes in ns.items():
        n=9756 if res=='500k' else 6864
        require(len(nodes)==n and [int(r['node_idx']) for r in nodes]==list(range(n)),'node axis')
        require(all(r['chrom'] in chroms for r in nodes),'non-nuclear node')
        for i,g in enumerate(genes):
            r=nodes[i];require(r['kind']=='gene' and r['gene_id']==g['gene_id'] and r['chrom']==g['chrom'] and json.loads(r['fragments_json'])==[[int(g['start0']),int(g['end0'])]],f'gene geometry {i}')
        require(all(r['kind']=='region' for r in nodes[2000:]),'region kind')
    require(set(parent)==set(range(9756)) and set(parent.values())==set(range(6864)),'parent axis')
    require(all(parent[i]==i for i in range(2000)),'gene parent')
    require(all(parent[i]>=2000 and ns['500k'][i]['chrom']==ns['1Mb'][parent[i]]['chrom'] and int(ns['500k'][i]['grid_index'])//2==int(ns['1Mb'][parent[i]]['grid_index']) for i in range(2000,9756)),'region parent')
    atoms=read(obs/'atoms.tsv'); require(len(atoms)==10188,'atom count')
    by=defaultdict(list)
    for idx,a in enumerate(atoms):
        c=a['chrom']; s,e=int(a['start0']),int(a['end0']); m=sig[int(a['signature_id'])]
        require(c in chroms and 0<=s<e<=chroms[c],f'atom bounds {idx}')
        require(all(0<=i<9756 and ns['500k'][i]['chrom']==c for i in m),f'atom chrom {idx}')
        by[c].append((s,e,m,idx))
    require(set(by)==set(chroms),'atom chromosomes')
    # Exact support reconciliation against supplied fragments in both resolutions.
    summary={}; edge_maps={}; segments_by={}
    for res,nodes in ns.items():
        support=defaultdict(list); segments=[]; boundary=[]; pair=defaultdict(lambda:[0,0,0]); per_chrom=[]
        for c,L in chroms.items():
            rows=by[c]; pos=0; merged=[]
            for s,e,m,idx in rows:
                require(s==pos,f'atom gap/overlap {c}:{pos}');pos=e
                m=m if res=='500k' else tuple(sorted({parent[i] for i in m}))
                for i in m:
                    li=support[i]
                    if li and li[-1][1]==s:li[-1][1]=e
                    else:li.append([s,e])
                if merged and merged[-1][2]==m:
                    merged[-1]=(merged[-1][0],e,m)
                else:merged.append((s,e,m))
            require(pos==L,f'chrom coverage {c}')
            for s,e,m in merged:segments.append((len(segments),c,s,e,','.join(map(str,m))))
            k0=len(boundary)
            for (s,x,a),(y,e,b) in zip(merged,merged[1:]):
                require(x==y,'boundary mismatch'); k=len(boundary)
                moves=transfer(a,b);amb=int(len(a)>1 or len(b)>1)
                require(moves,'empty transition')
                boundary.append((k,c,x,','.join(map(str,a)),','.join(map(str,b)),amb, json.dumps(moves,separators=(',',':'))))
                for i,j,q in moves:
                    edge=tuple(sorted((i,j)));p=pair[edge];p[0]+=1;p[1]+=q;p[2]+=amb
            per_chrom.append((c,len(merged),len(boundary)-k0))
        require(set(support)==set(range(len(nodes))),'missing support')
        for i,r in enumerate(nodes):require(support[i]==json.loads(r['fragments_json']),f'node support mismatch {res}:{i}')
        # All nodes must belong to exactly one connected component per chromosome.
        roots=list(range(len(nodes)))
        def root(i):
            while roots[i]!=i:roots[i]=roots[roots[i]];i=roots[i]
            return i
        for i,j in pair:
            require(i!=j and nodes[i]['chrom']==nodes[j]['chrom'],'invalid backbone pair');roots[root(i)]=root(j)
        comps=defaultdict(set)
        for i,r in enumerate(nodes):comps[r['chrom']].add(root(i))
        require(all(len(x)==1 for x in comps.values()) and len({root(i) for i in range(len(nodes))})==24,'chromosome connectivity')
        write(out/f'segments_{res}.tsv',['segment_id','chrom','start0','end0','members'],segments)
        write(out/f'boundaries_{res}.tsv',['boundary_id','chrom','position0','left_members','right_members','overlap_transition','transfers_mass4_json'],boundary)
        write(out/f'edges_{res}.tsv',['node_i','node_j','boundary_count','transfer_mass4','overlap_boundary_count'],[(i,j,*p) for (i,j),p in sorted(pair.items())])
        write(out/f'chromosomes_{res}.tsv',['chrom','segments','boundaries'],per_chrom)
        rel=Counter('G-G' if j<2000 else 'G-R' if i<2000 else 'R-R' for i,j in pair)
        summary[res]={'nodes':len(nodes),'segments':len(segments),'boundaries':len(boundary),'edges':len(pair),'components':24,'relation_edges':dict(rel),'edges_with_overlap_transition':sum(p[2]>0 for p in pair.values()),'multiple_boundary_edges':sum(p[0]>1 for p in pair.values()),'transfer_mass4':sum(p[1] for p in pair.values())}
        edge_maps[res]=pair
    # Coarse projection: drop edges that become intra-node, sum remaining evidence.
    projected=defaultdict(lambda:[0,0,0])
    for (i,j),p in edge_maps['500k'].items():
        a,b=sorted((parent[i],parent[j]))
        if a==b:continue
        for k in range(3):projected[a,b][k]+=p[k]
    require(dict(projected)==dict(edge_maps['1Mb']),'coarse projection differs')
    summary.update({'status':'G05C1_R1_BACKBONE_CANDIDATES_PASS','homolog_agnostic':True,'no_contacts_read':True,'coarse_projection_exact':True,'final_resolution_selected':False,'model_edge_weight_defined':False})
    (out/'summary.json').write_text(json.dumps(summary,indent=2,sort_keys=True)+'\n')
    return summary
