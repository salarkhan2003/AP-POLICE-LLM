# Training Module

## Overview

The training module handles model fine-tuning using LoRA (Low-Rank Adaptation) and related techniques. It provides configuration management, training scripts, and evaluation tools.

**Important**: Training adapts model behavior, terminology, and formatting. It does NOT provide current factual knowledge — use RAG for that.

## Structure

```
training/
├── README.md
├── __init__.py
├── configs/
│   ├── __init__.py
│   ├── base_config.yaml        # Base training configuration
│   ├── lora_config.yaml        # LoRA-specific configuration
│   └── evaluation_config.yaml  # Evaluation configuration
├── datasets/
│   ├── __init__.py
│   └── loaders.py              # Dataset loading utilities
├── scripts/
│   ├── __init__.py
│   ├── train.py                # Main training script
│   ├── evaluate.py             # Training evaluation
│   └── merge_lora.py           # Merge LoRA weights
├── lora/
│   ├── __init__.py
│   └── adapter.py              # LoRA adapter utilities
├── evaluation/
│   ├── __init__.py
│   └── metrics.py              # Training metrics
└── checkpoints/
    └── .gitkeep                # Checkpoint storage
```

## Configuration

### Base Configuration

```yaml
# configs/base_config.yaml
model:
  name: "meta-llama/Llama-3.2-1B"
  tokenizer: "meta-llama/Llama-3.2-1B"
  max_seq_length: 2048
  torch_dtype: "float16"
  device_map: "auto"

training:
  output_dir: "./checkpoints"
  num_train_epochs: 3
  per_device_train_batch_size: 4
  gradient_accumulation_steps: 4
  learning_rate: 2e-4
  weight_decay: 0.01
  warmup_ratio: 0.1
  lr_scheduler_type: "cosine"
  fp16: true
  logging_steps: 10
  save_steps: 100
  eval_steps: 100

dataset:
  train_path: "../data/synthetic/train.jsonl"
  eval_path: "../data/synthetic/eval.jsonl"
  max_samples: null  # null = use all
```

### LoRA Configuration

```yaml
# configs/lora_config.yaml
lora:
  rank: 16
  alpha: 32
  dropout: 0.05
  target_modules:
    - q_proj
    - v_proj
    - k_proj
    - o_proj
    - gate_proj
    - up_proj
    - down_proj
  bias: "none"
  task_type: "CAUSAL_LM"
```

## Usage

### Prepare Configuration

```bash
# Copy and customize configuration
cp training/configs/base_config.yaml training/configs/my_config.yaml
```

### Start Training

```bash
# Run training with configuration
python training/scripts/train.py --config training/configs/my_config.yaml
```

### Merge LoRA Weights

```bash
# Merge LoRA adapter with base model
python training/scripts/merge_lora.py \
  --base_model meta-llama/Llama-3.2-1B \
  --adapter_path ./checkpoints/adapter \
  --output_dir ./merged_model
```

## Training Process

1. **Configuration**: Set model, training, and LoRA parameters
2. **Data Loading**: Load and preprocess training datasets
3. **Model Setup**: Load base model and apply LoRA adapter
4. **Training**: Fine-tune with specified parameters
5. **Evaluation**: Evaluate on held-out data
6. **Checkpointing**: Save model checkpoints
7. **Merging**: Merge LoRA weights with base model (optional)

## What Fine-Tuning Achieves

- Adapts model behavior to police domain language
- Improves instruction following for police-specific tasks
- Teaches formatting preferences (FIR structure, report format)
- Handles Telugu ↔ English code-switching
- Aligns response style with departmental expectations

## What Fine-Tuning Does NOT Achieve

- Current factual knowledge (use RAG)
- Access to departmental documents (use RAG)
- Up-to-date legal references (use RAG)
- Real-time information (use RAG)

## Resource Requirements

### Minimum (Development)

- CPU training (slow but functional)
- 8GB RAM
- No GPU required

### Recommended (Evaluation)

- GPU with 16GB+ VRAM
- 32GB RAM
- SSD storage

### Production (Future)

- Multi-GPU setup
- 64GB+ RAM
- High-speed storage

## Monitoring

Training metrics are logged to:

- Console output
- `training/checkpoints/` (model checkpoints)
- TensorBoard logs (optional)

## TODO

- [ ] Implement distributed training support
- [ ] Add mixed precision training optimization
- [ ] Create training data validation pipeline
- [ ] Add early stopping and model selection
- [ ] Implement learning rate scheduling
- [ ] Add gradient clipping
- [ ] Create training visualization dashboard
- [ ] Add model performance tracking
