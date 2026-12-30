import json
from pathlib import Path
import pyarrow.parquet as pq
from huggingface_hub import hf_hub_download, snapshot_download
from transformers import AutoTokenizer
import config as cfg

snapshot = Path(snapshot_download(cfg.MODEL, revision=cfg.MODEL_SHA,
                                  allow_patterns=['*.json','*.safetensors','tokenizer*','*.model'],
                                  max_workers=4))
assert snapshot.name == cfg.MODEL_SHA
parquet = Path(hf_hub_download(cfg.DATA, filename=cfg.FILE, repo_type='dataset', revision=cfg.DATA_SHA))
assert cfg.DATA_SHA in parquet.parts
tokenizer = AutoTokenizer.from_pretrained(snapshot, local_files_only=True)
eos = tokenizer.eos_token_id
if eos is None:
    raise RuntimeError('Missing EOS')
data = []
for index, row in enumerate(pq.read_table(parquet, columns=['question','answer']).to_pylist()):
    prompt = tokenizer.encode('Question: ' + row['question'] + '\nAnswer:', add_special_tokens=True)
    answer = tokenizer.encode(' ' + row['answer'], add_special_tokens=False) + [eos]
    ids = prompt + answer
    n = len(ids)
    if n > cfg.WIDTH:
        continue
    data.append(dict(index=index, input_ids=ids + [eos]*(cfg.WIDTH-n),
                     attention_mask=[1]*n+[0]*(cfg.WIDTH-n),
                     labels=[-100]*len(prompt)+answer+[-100]*(cfg.WIDTH-n)))
    if len(data) == cfg.STEPS*cfg.WORLD:
        break
assert len(data) == cfg.STEPS*cfg.WORLD
Path('examples.json').write_text(json.dumps(data))
Path('snapshot.path').write_text(str(snapshot))
