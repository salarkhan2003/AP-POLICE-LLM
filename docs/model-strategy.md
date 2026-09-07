# Model Strategy

## Overview

This document describes the LLM strategy for the AP Police LLM project.

## Current Model: Qwen3-1.7B

### Why Qwen3-1.7B?

Qwen3-1.7B is selected as the research model for the following reasons:

1. **Size**: 1.7B parameters is small enough to run on consumer hardware (CPU or modest GPU)
2. **Performance**: Strong performance on reasoning and instruction-following tasks
3. **Multilingual**: Good support for English and Indian languages
4. **License**: Apache 2.0 license allows commercial use
5. **Hugging Face**: Available directly from Hugging Face Hub

### Model Specifications

| Property | Value |
|----------|-------|
| Model Name | Qwen/Qwen3-1.7B |
| Parameters | 1.7B |
| Architecture | Transformer (Decoder-only) |
| Context Length | 32,768 tokens |
| License | Apache 2.0 |
| Languages | English, Chinese, + 27 others |

### Hardware Requirements

| Device | Performance | Notes |
|--------|-------------|-------|
| NVIDIA GPU (4GB+ VRAM) | Good with 4-bit quantization | GTX 1650 tested and working |
| NVIDIA GPU (8GB+ VRAM) | Fast (5-10s per response) | Recommended for production |
| Apple Silicon (M1/M2/M3) | Good (10-20s per response) | Uses MPS acceleration |
| CPU only | Slow (20-60s per response) | Works, but not recommended |

### GTX 1650 (4GB VRAM) Configuration

Tested and verified working with 4-bit quantization:

```env
LLM_PROVIDER=qwen_local
LLM_MODEL=Qwen/Qwen3-1.7B
LLM_DEVICE=cuda
LOCAL_MODEL_4BIT=true
```

Required packages:
```bash
pip install transformers torch accelerate bitsandbytes
```

### Configuration

```env
# .env configuration
LLM_PROVIDER=qwen_local
LLM_MODEL=Qwen/Qwen3-1.7B
LLM_DEVICE=auto
LOCAL_MODEL_4BIT=true
MAX_NEW_TOKENS=2048
TEMPERATURE=0.7
TOP_P=0.9
```

### Device Detection

The system automatically detects the best available device:

1. **CUDA** (NVIDIA GPU) - If available, uses GPU acceleration
2. **MPS** (Apple Silicon) - If available, uses Metal Performance Shaders
3. **CPU** - Fallback, works everywhere

To override auto-detection:
```env
LLM_DEVICE=cpu    # Force CPU
LLM_DEVICE=cuda   # Force CUDA
```

## Model Loading

### QwenLocalProvider

The `QwenLocalProvider` class in `backend/app/llm/provider.py` is the recommended provider for local Qwen models:

- **4-bit quantization** via bitsandbytes (NF4) for small VRAM GPUs
- **Automatic CUDA/CPU fallback** based on hardware detection
- **Lazy loading** — model loads once on first query, reused across requests
- **Clean output** — uses `apply_chat_template(enable_thinking=False)` to suppress thinking tags
- **Attention mask handling** — properly passes attention_mask to avoid warnings
- **Repetition penalty** — prevents repetitive outputs

### Lazy Loading

The model is **not** loaded at application startup. Instead:

1. Application starts instantly
2. First query triggers model download (if not cached)
3. Model is loaded into memory
4. Subsequent queries use cached model

### First Query Behavior

On first query:
- Model files are downloaded from Hugging Face Hub (~3.4 GB)
- Model is loaded into RAM/VRAM
- This may take 1-2 minutes on first run
- Subsequent queries are fast

### Memory Requirements

| Component | RAM Usage |
|-----------|-----------|
| Model weights | ~3.4 GB |
| Tokenizer | ~10 MB |
| KV cache | ~1 GB |
| **Total** | ~4.5 GB |

## Prompt Engineering

### Grounding Instructions

The system uses a grounded prompt that instructs the model to:

1. **Answer using only retrieved context**
2. **Never invent information**
3. **Explicitly say when context is insufficient**
4. **Cite retrieved sources**
5. **Distinguish source-backed facts from uncertainty**
6. **Not fabricate legal citations**

### Example Prompt

```
You are an AI assistant for the Andhra Pradesh Police.
Answer the question using ONLY the information provided in the context below.

IMPORTANT RULES:
1. DO NOT invent or make up information
2. DO NOT use your general knowledge
3. ALWAYS cite your sources using [Source N] format
4. If the context doesn't contain enough information, say "I don't have enough information..."
5. Distinguish between facts from sources and your uncertainty

Context:
[Source 1] Document Title (Type, Page N):
Relevant content here...

Question: What is an FIR?

Answer:
```

## Switching Models

### To Use a Different Model

1. Change the model name in `.env`:
```env
LLM_MODEL=meta-llama/Llama-3.2-1B
```

2. Update dtype if needed:
```env
LLM_DTYPE=float16
```

3. Restart the backend

### Compatible Models

Any Hugging Face causal language model should work:

| Model | Parameters | Notes |
|-------|------------|-------|
| Qwen/Qwen3-1.7B | 1.7B | Current default |
| Qwen/Qwen3-0.6B | 0.6B | Smaller, faster |
| meta-llama/Llama-3.2-1B | 1B | Alternative |
| microsoft/Phi-3-mini-4k-instruct | 3.8B | Better quality |
| google/gemma-2-2b-it | 2B | Google's model |

### Model Selection Criteria

When choosing a model:

1. **Size**: Smaller models run faster on CPU
2. **License**: Check commercial use restrictions
3. **Performance**: Test on your specific use case
4. **Context Length**: Ensure it fits your chunks

## Limitations

### Current Limitations

1. **No Training**: Model is not fine-tuned on police data
2. **General Knowledge**: Uses general knowledge, not domain-specific
3. **Hallucination Risk**: May still hallucinate despite grounding instructions
4. **Context Window**: Limited to 32K tokens
5. **No Memory**: No conversation history between queries

### Mitigations

1. **Retrieval**: Ground responses in retrieved documents
2. **Citations**: Force model to cite sources
3. **Conservative Generation**: Lower temperature reduces hallucination
4. **Chunking**: Keep chunks small and focused
5. **Validation**: Always verify with official sources

## Future Improvements

### Phase 3: Fine-tuning

1. **Domain Adaptation**: Fine-tune on AP Police SOPs and regulations
2. **Instruction Tuning**: Train on police-specific Q&A pairs
3. **RLHF**: Add human feedback for better responses

### Production Considerations

1. **Quantization**: Use 4-bit or 8-bit quantization for faster inference
2. **Batching**: Process multiple queries simultaneously
3. **Caching**: Cache common responses
4. **Fallback**: Use API fallback for complex queries

## References

- [Qwen3 Documentation](https://qwen.readthedocs.io/)
- [Hugging Face Transformers](https://huggingface.co/docs/transformers/)
- [Apache 2.0 License](https://www.apache.org/licenses/LICENSE-2.0)
