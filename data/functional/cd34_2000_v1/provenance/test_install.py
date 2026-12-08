import unittest, json, hashlib, tempfile, csv, gzip
from unittest.mock import patch
from pathlib import Path
import numpy as np,pandas as pd
from build_subgraph import induce,counts,sha
from archive_annotation import PINS, GTF, TSV, archive, read_chrom_sizes
import g02
class TestInstall(unittest.TestCase):
 def test_induce_orientation_features(self):
    axis=['C','A','B'];p=np.array([0,2,4,5]);j=np.array([1,2,0,1,1]);a=np.arange(40).reshape(5,8);old,pp,jj,ee=induce(axis,p,j,a,['A','C']);np.testing.assert_array_equal(old,[1,0]);np.testing.assert_array_equal(pp,[0,2,3]);np.testing.assert_array_equal(jj,[0,1,0]);np.testing.assert_array_equal(ee,a[[3,2,0]])
 def test_loop_count(self):
    p=np.array([0,2,3]);j=np.array([0,1,0]);a=np.zeros((3,8),int);a[:,0]=1;a[0,6:8]=1;c=counts(p,j,a);self.assertEqual(c['all']['union'],3);self.assertEqual(c['nonloop']['union'],2);self.assertEqual(c['native_loops']['trrust'],1)
 def test_accepted_evidence(self):
    q=Path(__file__).parent;f=q/'accepted/balanced_98_2000.tsv';d=pd.read_csv(f,sep='\t');self.assertEqual(sha(f),'498946a670ad4d7363e81c64fcd7bfa5f61c5f0b9e3d8cb20b7bd824c6b68bbc');self.assertEqual(len(d),2000);self.assertEqual(d.gene_id.tolist(),sorted(set(d.gene_id)));s=json.loads((q/'accepted/summary.json').read_text())['results'][0];c=json.loads((q/'expected_counts.json').read_text());self.assertEqual(c['nonloop'],{k:v['arcs'] for k,v in s['relations'].items()});self.assertEqual(c['all']['union'],233632)
 def test_pins(self):
    for h in PINS.values():self.assertRegex(h,'^[0-9a-f]{64}$')
 def test_actual_g02_chrom_sizes(self):
    f=Path(__file__).parent/'fixtures/chrom.sizes';self.assertEqual(sha(f),PINS['chrom.sizes']);cs=read_chrom_sizes(f);self.assertEqual(list(cs),g02.CHROMS);self.assertEqual(len(cs),25);self.assertEqual(cs['chr1'],248956422);self.assertEqual(cs['chrM'],16569)
 def test_bad_chrom_sizes(self):
    orig=(Path(__file__).parent/'fixtures/chrom.sizes').read_text();lines=orig.splitlines();cases={'bad header':orig.replace('length_bp','length',1),'duplicate':orig+lines[1]+'\n','missing':'\n'.join(lines[:-1])+'\n','noninteger':orig.replace('248956422','length_bp',1),'zero':orig.replace('248956422','0',1),'wrong sentinel':orig.replace('248956422','248956423',1),'extra column':orig.replace('chr1\t248956422','chr1\t248956422\textra',1),'unexpected chr':orig.replace('chr1\t','chrUn\t',1)}
    with tempfile.TemporaryDirectory() as tmp:
        f=Path(tmp)/'sizes'
        for name,text in cases.items():
            with self.subTest(name=name):
                f.write_text(text)
                with self.assertRaises(ValueError):read_chrom_sizes(f)
 def test_archive_integration_synthetic_annotation(self):
    # Actual frozen chromosome-size bytes and actual selected rows; full-size synthetic GTF/TSV pair.
    # Only TEST pins for the synthetic annotation pair are substituted; production pins are unchanged.
    root=Path(__file__).parent;genes=root/'accepted/balanced_98_2000.tsv';sizes=root/'fixtures/chrom.sizes'
    with genes.open(newline='') as f: selected=list(csv.DictReader(f,delimiter='\t'))
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);gt=tmp/GTF;ts=tmp/TSV;out=tmp/'archive'
        with gzip.open(gt,'wt',encoding='utf-8') as gf,gzip.open(ts,'wt',encoding='utf-8',newline='') as tf:
            gf.write('#!genome-build GRCh38.p14\n');w=csv.writer(tf,delimiter='\t');w.writerow(['gene_id','gene_version','gene_name','gene_biotype','chrom','start','end','strand'])
            def emit(gid,ch,start,end,strand,symbol):
                raw='MT' if ch=='chrM' else ch[3:];attrs=f'gene_id "{gid}"; gene_version "1"; gene_name "{symbol}"; gene_biotype "protein_coding";';gf.write('\t'.join(map(str,[raw,'test','gene',start,end,'.',strand,'.',attrs]))+'\n');w.writerow([gid,'1',symbol,'protein_coding',raw,start,end,strand])
            for r in selected:emit(r['gene_id'],r['chrom'],int(r['start0'])+1,int(r['end0']),r['strand'],r['symbol'])
            for i in range(78724-len(selected)):emit(f'ENSG{99000000000+i:011d}','chr1',i+1,i+1,'+','synthetic')
        with patch.dict(PINS,{GTF:sha(gt),TSV:sha(ts)}):m=archive(gt,ts,sizes,out,genes)
        self.assertEqual(m['unique_primary_genes'],78724);self.assertEqual(sha(out/'chrom.sizes'),PINS['chrom.sizes']);self.assertEqual(sha(out/GTF),sha(gt));self.assertEqual(sha(out/TSV),sha(ts));self.assertEqual(len((out/'genes_e113_primary_0based.tsv').read_text().splitlines()),78725)
if __name__=='__main__':unittest.main()
