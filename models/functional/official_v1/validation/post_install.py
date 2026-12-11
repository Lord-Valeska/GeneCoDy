import sys,inspect,torch,json
from pathlib import Path
from models.functional.official_v1 import load_functional
from models.functional.official_v1.model import FunctionalField
repo=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]);assert Path(inspect.getfile(FunctionalField)).resolve()==repo/'models/functional/official_v1/model.py'
torch.set_num_threads(1);torch.set_default_dtype(torch.float64);torch.use_deterministic_algorithms(True);torch.manual_seed(0)
i,f=load_functional(repo);x=f.validate_initial(i.expression(0));
with torch.no_grad():o=f.components(x);assert torch.isfinite(o['F']).all() and torch.equal(o['F'],o['I']+o['L']+o['R'])
(out/'post_install.json').write_text(json.dumps({'status':'PASS','module':str(inspect.getfile(FunctionalField)),'parameters':sum(p.numel() for p in f.parameters()),'n_arcs':len(i.src)},indent=2)+'\n')
