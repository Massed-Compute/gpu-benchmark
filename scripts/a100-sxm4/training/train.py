import json
import os
import time
from pathlib import Path
from datetime import timedelta
import deepspeed
import torch
import torch.distributed as dist
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, set_seed
from transformers.integrations import HfDeepSpeedConfig
import config as cfg

def main():
    rank = int(os.environ['LOCAL_RANK'])
    torch.cuda.set_device(rank)
    deepspeed.init_distributed(dist_backend='nccl', timeout=timedelta(minutes=30))
    if dist.get_world_size() != cfg.WORLD or dist.get_rank() != rank:
        raise RuntimeError('Requires one node with exactly eight ranks')
    set_seed(cfg.SEED)
    inputs = json.loads(Path('examples.json').read_text())
    snapshot = Path(Path('snapshot.path').read_text())
    if snapshot.name != cfg.MODEL_SHA:
        raise ValueError('Model revision differs from plan')
    # Keep reference alive through parameter loading for ZeRO-3 partitioning.
    hf_ds = HfDeepSpeedConfig(cfg.DS)
    base = AutoModelForCausalLM.from_pretrained(
        snapshot, local_files_only=True, torch_dtype=torch.bfloat16,
        use_safetensors=True, attn_implementation='sdpa', use_cache=False)
    # Avoid recompute metadata mismatches with ZeRO-3 sharded parameters.
    base.gradient_checkpointing_disable()
    lora = LoraConfig(task_type='CAUSAL_LM', r=16, lora_alpha=32, lora_dropout=0.0,
                      bias='none', target_modules=['q_proj','v_proj'])
    model = get_peft_model(base, lora, autocast_adapter_dtype=False)
    trainable = {n:p for n,p in model.named_parameters() if p.requires_grad}
    if not trainable or any('lora_' not in name for name in trainable):
        raise RuntimeError('Expected LoRA-only training')
    optimizer = torch.optim.AdamW(trainable.values(), lr=2e-4, weight_decay=0.0)
    engine, _, _, _ = deepspeed.initialize(model=model, optimizer=optimizer, config=cfg.DS)
    engine.train()
    def sync_time():
        torch.cuda.synchronize()
        dist.barrier()
        return time.perf_counter()
    rows = []
    started = sync_time()
    for step in range(cfg.STEPS):
        if step == cfg.WARMUP:
            warm = sync_time()
        t = time.perf_counter()
        sample = inputs[step*cfg.WORLD+rank]
        batch = {k:torch.tensor([sample[k]],device=rank,dtype=torch.long)
                 for k in ('input_ids','attention_mask','labels')}
        loss = engine(**batch).loss
        engine.backward(loss)
        engine.step()
        avg = loss.detach().float().clone()
        dist.all_reduce(avg)
        avg /= cfg.WORLD
        if not torch.isfinite(avg).item() or engine.global_steps != step+1 or engine.skipped_steps:
            raise RuntimeError('Nonfinite loss, skipped or missing optimizer update')
        torch.cuda.synchronize()
        rows.append(dict(step=step+1, mean_loss=avg.item(), step_seconds=time.perf_counter()-t))
        if rank == 0:
            print(json.dumps(rows[-1]), flush=True)
    end = sync_time()
    peak = torch.tensor([torch.cuda.max_memory_allocated(rank),
                         torch.cuda.max_memory_reserved(rank)], device=rank, dtype=torch.int64)
    peaks = [torch.empty_like(peak) for _ in range(cfg.WORLD)]
    dist.all_gather(peaks, peak)
    # Only gather adapter tensors, never the frozen 70B base.
    with deepspeed.zero.GatheredParameters(list(trainable.values()), modifier_rank=None):
        if rank == 0:
            state = {n:p.detach().cpu().clone() for n,p in trainable.items()}
            if not all(torch.isfinite(v).all().item() for v in state.values()):
                raise RuntimeError('Nonfinite adapter')
            if not any(v.count_nonzero().item() for n,v in state.items() if 'lora_B' in n):
                raise RuntimeError('No adapter updates')
            model.peft_config['default'].base_model_name_or_path = cfg.MODEL
            model.peft_config['default'].revision = cfg.MODEL_SHA
            model.save_pretrained('adapter', state_dict=state, safe_serialization=True,
                                  save_embedding_layers=False)
            if not Path('adapter/adapter_model.safetensors').is_file():
                raise RuntimeError('No adapter saved')
            results = dict(model=cfg.MODEL, model_revision=cfg.MODEL_SHA,
                           dataset=cfg.DATA, dataset_revision=cfg.DATA_SHA,
                           dataset_file=cfg.FILE, source_rows=[e['index'] for e in inputs],
                           nonpadding_tokens=sum(sum(e['attention_mask']) for e in inputs),
                           sequence_length=cfg.WIDTH, seed=cfg.SEED, world_size=cfg.WORLD,
                           deepspeed=cfg.DS, gradient_checkpointing=False, optimizer='AdamW', learning_rate=2e-4,
                           samples=len(inputs), warmup_steps=cfg.WARMUP,
                           training_seconds=end-started, training_samples_s=len(inputs)/(end-started),
                           steady_seconds=end-warm, steady_samples_s=(cfg.STEPS-cfg.WARMUP)*cfg.WORLD/(end-warm),
                           peak_allocated_bytes=[p[0].item() for p in peaks],
                           peak_reserved_bytes=[p[1].item() for p in peaks], steps=rows)
            Path('raw/training.json').write_text(json.dumps(results,indent=2)+'\n')
    dist.barrier()
    dist.destroy_process_group()

if __name__ == '__main__':
    main()
