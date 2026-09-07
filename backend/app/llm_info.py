"""LLM Information CLI command.

Usage:
    python -m backend.app.llm_info
"""

import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))


def main():
    """Display LLM configuration and device information."""
    print("=" * 60)
    print("AP Police LLM - Model Information")
    print("=" * 60)

    # Load settings
    try:
        from backend.app.core.config import settings
        print(f"\nConfiguration:")
        print(f"  LLM_PROVIDER:    {settings.LLM_PROVIDER}")
        print(f"  LLM_MODEL:       {settings.LLM_MODEL}")
        print(f"  LLM_DEVICE:      {settings.LLM_DEVICE}")
        print(f"  MAX_NEW_TOKENS:  {settings.MAX_NEW_TOKENS}")
        print(f"  TEMPERATURE:     {settings.TEMPERATURE}")
        print(f"  TOP_P:           {settings.TOP_P}")
    except Exception as e:
        print(f"Error loading config: {e}")
        return

    # Check CUDA availability
    print(f"\nHardware:")
    try:
        import torch
        # Check if torch has required attributes
        torch_version = getattr(torch, "__version__", "unknown")
        print(f"  PyTorch version: {torch_version}")

        # Check if torch has CUDA support
        if hasattr(torch, "cuda"):
            try:
                cuda_available = torch.cuda.is_available()
                print(f"  CUDA available:  {cuda_available}")
                if cuda_available:
                    print(f"  CUDA version:    {torch.version.cuda}")
                    print(f"  GPU count:       {torch.cuda.device_count()}")
                    for i in range(torch.cuda.device_count()):
                        print(f"  GPU {i}:           {torch.cuda.get_device_name(i)}")
                        props = torch.cuda.get_device_properties(i)
                        print(f"    Memory:        {props.total_memory / 1024**3:.1f} GB")
                        print(f"    Compute:       {props.major}.{props.minor}")
                else:
                    print(f"  (No GPU detected - will use CPU)")
            except AttributeError:
                print(f"  CUDA:            NOT AVAILABLE (incomplete torch.cuda)")
                print(f"  (Will use CPU)")
        else:
            print(f"  CUDA:            NOT AVAILABLE (torch.cuda not found)")
            print(f"  (Will use CPU)")
    except ImportError:
        print(f"  PyTorch:         NOT INSTALLED")
        print(f"  Install with:    pip install torch")

    # Detect best device
    print(f"\nDevice Detection:")
    try:
        from backend.app.llm.provider import detect_device
        device = detect_device()
        print(f"  Selected device: {device}")
    except ImportError as e:
        print(f"  Error: {e}")

    # Try to create provider
    print(f"\nProvider Initialization:")
    try:
        from backend.app.llm.provider import create_llm_provider
        provider = create_llm_provider(
            provider_type=settings.LLM_PROVIDER,
            model_name=settings.LLM_MODEL,
            device=settings.LLM_DEVICE,
        )
        print(f"  Provider type:   {type(provider).__name__}")

        # Get model info (without loading)
        info = provider.get_model_info()
        for key, value in info.items():
            print(f"  {key:16}  {value}")

        if settings.LLM_PROVIDER == "huggingface":
            print(f"\n  Note: Model will be lazy-loaded on first query.")
            print(f"  First query may take 1-2 minutes to download model.")
    except Exception as e:
        print(f"  Error creating provider: {e}")

    # Dependencies check
    print(f"\nDependencies:")
    deps = {
        "torch": "PyTorch",
        "transformers": "Hugging Face Transformers",
        "sentence_transformers": "Sentence Transformers",
        "asyncpg": "Async PostgreSQL driver",
        "pgvector": "pgvector extension",
    }
    for module, name in deps.items():
        try:
            __import__(module)
            print(f"  {name:30}  INSTALLED")
        except ImportError:
            print(f"  {name:30}  NOT INSTALLED")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    main()
