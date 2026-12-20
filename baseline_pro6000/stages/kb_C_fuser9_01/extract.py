if __name__=="__main__": import stage_lock
from pathlib import Path
import json
from Fuser.subgraph_extractor import extract_subgraphs_to_json
if __name__=='__main__':
    run,path=extract_subgraphs_to_json(Path('problem.py').resolve(),'gpt-5',1,5,600,180)
    items=json.loads(path.read_text())
    assert items and all(str(i.get('id','x')) not in ('.','..','') and '/' not in str(i.get('id')) for i in items),items
    Path('subpath').write_text(str(path.resolve()))
    print('EXTRACTED',len(items),path)
