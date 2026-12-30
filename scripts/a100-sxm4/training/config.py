MODEL = 'deepseek-ai/DeepSeek-R1-Distill-Llama-70B'
MODEL_SHA = 'b1c0b44b4369b597ad119a196caf79a9c40e141e'
DATA = 'openai/gsm8k'
DATA_SHA = '740312add88f781978c0658806c59bc2815b9866'
FILE = 'main/train-00000-of-00001.parquet'
WORLD, STEPS, WARMUP, WIDTH, SEED = 8, 64, 4, 512, 42
DS = {
    'train_micro_batch_size_per_gpu': 1,
    'gradient_accumulation_steps': 1,
    'train_batch_size': WORLD,
    'gradient_clipping': 1.0,
    'bf16': {'enabled': True},
    'zero_optimization': {'stage': 3, 'overlap_comm': True, 'contiguous_gradients': True,
                          'reduce_bucket_size': 50_000_000, 'stage3_prefetch_bucket_size': 45_000_000},
    'zero_allow_untested_optimizer': True,
    'steps_per_print': 10,
}
