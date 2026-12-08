import sys,json
from pathlib import Path
from pilot import EXPECTED,sha,git,dump
p=Path(sys.argv[1]);d={'git':git(),'hashes':{str(k):sha(k) for k in EXPECTED},'expected_match':all(sha(k)==v for k,v in EXPECTED.items())};dump(p,d)
if not d['expected_match']:raise SystemExit(1)
if len(sys.argv)>2 and d!=json.loads(Path(sys.argv[2]).read_text()):raise SystemExit('protected inputs or git changed')
