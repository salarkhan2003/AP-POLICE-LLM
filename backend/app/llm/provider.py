"""LLM provider abstraction."""

import os
from abc import ABC, abstractmethod
from typing import Optional
import logging

logger = logging.getLogger(__name__)

# Ensure HuggingFace cache dir is set before any HF import
HF_HOME = os.getenv("HF_HOME", "./hf_cache")
os.environ.setdefault("HF_HOME", HF_HOME)
os.environ.setdefault("TRANSFORMERS_CACHE", HF_HOME)
os.makedirs(HF_HOME, exist_ok=True)
logger.info(f"HuggingFace cache: {HF_HOME}")


class LLMProvider(ABC):
    """Abstract base class for LLM providers."""

    @abstractmethod
    async def generate(
        self,
        prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.1,
        top_p: float = 0.9,
        stop: Optional[list[str]] = None,
        **kwargs,
    ) -> str:
        """Generate text from prompt.

        Args:
            prompt: Input prompt.
            max_tokens: Maximum tokens to generate.
            temperature: Sampling temperature.
            top_p: Top-p sampling parameter.
            stop: Stop sequences.

        Returns:
            Generated text.
        """
        ...

    @abstractmethod
    def count_tokens(self, text: str) -> int:
        """Count tokens in text.

        Args:
            text: Input text.

        Returns:
            Number of tokens.
        """
        ...

    @abstractmethod
    def get_model_info(self) -> dict:
        """Get information about the current model.

        Returns:
            Dictionary with model information.
        """
        ...

    @abstractmethod
    def is_loaded(self) -> bool:
        """Check if model is loaded.

        Returns:
            True if model is ready for inference.
        """
        ...


def detect_device() -> str:
    """Detect the best available device.

    Returns:
        Device string (cuda, mps, or cpu).
    """
    try:
        import torch
        # Check if torch has CUDA support
        if hasattr(torch, "cuda") and torch.cuda.is_available():
            device_name = torch.cuda.get_device_name(0)
            logger.info(f"CUDA available: {device_name}")
            return "cuda"
        elif hasattr(torch.backends, "mps") and torch.backends.mps.is_available():
            logger.info("MPS (Apple Silicon) available")
            return "mps"
        else:
            logger.info("Using CPU (no GPU detected)")
            return "cpu"
    except (ImportError, AttributeError):
        logger.warning("PyTorch not installed or incomplete, defaulting to CPU")
        return "cpu"


def get_torch_dtype(dtype_str: str):
    """Convert string dtype to torch dtype.

    Args:
        dtype_str: String representation of dtype (auto, float16, bfloat16, float32).

    Returns:
        torch.dtype or None for auto.
    """
    try:
        import torch
        dtype_map = {
            "float16": torch.float16,
            "bfloat16": torch.bfloat16,
            "float32": torch.float32,
        }
        if dtype_str == "auto":
            return "auto"
        return dtype_map.get(dtype_str, torch.float16)
    except ImportError:
        return None


class HuggingFaceLLMProvider(LLMProvider):
    """Hugging Face model provider for local inference.

    Supports Qwen, Llama, and other causal language models.
    Uses lazy loading to avoid downloading models at import time.
    """

    def __init__(
        self,
        model_name: str = "Qwen/Qwen3-1.7B",
        device: Optional[str] = None,
        dtype: str = "auto",
        max_new_tokens: int = 2048,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ):
        """Initialize Hugging Face provider.

        Args:
            model_name: Name of the Hugging Face model.
            device: Device to run inference on (auto, cpu, cuda, mps).
                    If None or "auto", auto-detects best device.
            dtype: Data type for model (auto, float16, bfloat16, float32).
            max_new_tokens: Default max tokens to generate.
            temperature: Default sampling temperature.
            top_p: Default top-p sampling parameter.
        """
        self.model_name = model_name
        self.dtype = dtype
        self.max_new_tokens = max_new_tokens
        self.temperature = temperature
        self.top_p = top_p
        self._model = None
        self._tokenizer = None
        self._loaded = False
        self._load_error = None

        # Auto-detect device if not specified
        if device is None or device == "auto":
            self.device = detect_device()
        else:
            self.device = device

        logger.info(f"LLM Provider initialized: model={model_name}, device={self.device}")

    def _load_model(self):
        """Lazy load the model and tokenizer.

        Raises:
            ImportError: If transformers/torch not installed.
            RuntimeError: If model loading fails.
        """
        if self._loaded:
            return

        if self._load_error:
            raise RuntimeError(f"Previous load failed: {self._load_error}")

        try:
            from transformers import AutoModelForCausalLM, AutoTokenizer
            import torch

            logger.info(f"Loading model: {self.model_name}")
            logger.info(f"Device: {self.device}")
            logger.info(f"Dtype: {self.dtype}")

            # Load tokenizer
            self._tokenizer = AutoTokenizer.from_pretrained(
                self.model_name,
                trust_remote_code=True,
            )

            # Determine device map
            device_map = None
            if self.device == "cuda":
                device_map = "auto"
            elif self.device == "mps":
                device_map = "mps"
            else:
                device_map = "cpu"

            # Get torch dtype
            torch_dtype = get_torch_dtype(self.dtype)

            # Load model
            self._model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch_dtype,
                device_map=device_map,
                trust_remote_code=True,
            )

            # Ensure model is on correct device for non-auto device_map
            if device_map not in ["auto", "cuda"]:
                self._model = self._model.to(self.device)

            self._loaded = True
            logger.info(f"Model loaded successfully on {self.device}")

            # Log model info
            if hasattr(self._model, "num_parameters"):
                params = self._model.num_parameters()
                logger.info(f"Model parameters: {params:,}")

        except ImportError as e:
            self._load_error = str(e)
            raise ImportError(
                "transformers/torch not installed. "
                "Install with: pip install transformers torch"
            )
        except Exception as e:
            self._load_error = str(e)
            raise RuntimeError(f"Failed to load model {self.model_name}: {e}")

    async def generate(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        stop: Optional[list[str]] = None,
        **kwargs,
    ) -> str:
        """Generate text using Hugging Face model.

        Args:
            prompt: Input prompt.
            max_tokens: Maximum tokens to generate (uses default if None).
            temperature: Sampling temperature (uses default if None).
            top_p: Top-p sampling parameter (uses default if None).
            stop: Stop sequences.

        Returns:
            Generated text.
        """
        self._load_model()

        import torch

        # Use defaults if not specified
        max_tokens = max_tokens or self.max_new_tokens
        temperature = temperature if temperature is not None else self.temperature
        top_p = top_p if top_p is not None else self.top_p

        # Tokenize input
        inputs = self._tokenizer(prompt, return_tensors="pt")
        inputs = {k: v.to(self._model.device) for k, v in inputs.items()}

        input_length = inputs["input_ids"].shape[1]

        # Generation parameters
        gen_kwargs = {
            "max_new_tokens": max_tokens,
            "temperature": temperature,
            "top_p": top_p,
            "do_sample": temperature > 0,
            "pad_token_id": self._tokenizer.eos_token_id,
        }

        # Generate
        with torch.no_grad():
            outputs = self._model.generate(**inputs, **gen_kwargs)

        # Decode only the generated tokens
        generated_tokens = outputs[0][input_length:]
        response = self._tokenizer.decode(generated_tokens, skip_special_tokens=True)

        # Apply stop sequences
        if stop:
            for stop_seq in stop:
                if stop_seq in response:
                    response = response[:response.index(stop_seq)]

        return response.strip()

    def count_tokens(self, text: str) -> int:
        """Count tokens in text.

        Args:
            text: Input text.

        Returns:
            Number of tokens.
        """
        self._load_model()
        return len(self._tokenizer.encode(text))

    def get_model_info(self) -> dict:
        """Get model information.

        Returns:
            Dictionary with model info.
        """
        info = {
            "provider": "huggingface",
            "model": self.model_name,
            "device": self.device,
            "dtype": self.dtype,
            "loaded": self._loaded,
            "max_new_tokens": self.max_new_tokens,
            "temperature": self.temperature,
            "top_p": self.top_p,
        }

        if self._loaded and self._model and hasattr(self._model, "num_parameters"):
            info["parameters"] = self._model.num_parameters()

        if self._load_error:
            info["load_error"] = self._load_error

        return info

    def is_loaded(self) -> bool:
        """Check if model is loaded.

        Returns:
            True if model is ready for inference.
        """
        return self._loaded


class QwenLocalProvider(LLMProvider):
    """Local Qwen model provider with 4-bit quantization support.

    Designed for consumer GPUs (GTX 1650 4GB) with automatic CUDA/CPU fallback.
    Uses apply_chat_template with enable_thinking=False for clean output.
    Model is lazy-loaded once and reused across requests.
    """

    def __init__(
        self,
        model_name: str = "Qwen/Qwen3-1.7B",
        device: Optional[str] = None,
        use_4bit: bool = True,
        max_new_tokens: int = 2048,
        temperature: float = 0.7,
        top_p: float = 0.9,
    ):
        self.model_name = model_name
        self.use_4bit = use_4bit
        self.max_new_tokens = max_new_tokens
        self.temperature = temperature
        self.top_p = top_p
        self._model = None
        self._tokenizer = None
        self._loaded = False
        self._load_error = None

        if device is None or device == "auto":
            self.device = detect_device()
        else:
            self.device = device

        logger.info(f"QwenLocalProvider initialized: model={model_name}, device={self.device}, 4bit={use_4bit}")

    def _load_model(self):
        if self._loaded:
            return
        if self._load_error:
            raise RuntimeError(f"Previous load failed: {self._load_error}")

        try:
            import torch
            from transformers import AutoModelForCausalLM, AutoTokenizer

            logger.info(f"Loading Qwen model: {self.model_name} (device={self.device}, 4bit={self.use_4bit})")

            self._tokenizer = AutoTokenizer.from_pretrained(
                self.model_name, trust_remote_code=True
            )

            if self._tokenizer.pad_token is None:
                self._tokenizer.pad_token = self._tokenizer.eos_token

            if self.device == "cuda" and self.use_4bit:
                try:
                    from bitsandbytes import BitsAndBytesConfig
                    quant_config = BitsAndBytesConfig(
                        load_in_4bit=True,
                        bnb_4bit_quant_type="nf4",
                        bnb_4bit_compute_dtype=torch.float16,
                        bnb_4bit_use_double_quant=True,
                    )
                    self._model = AutoModelForCausalLM.from_pretrained(
                        self.model_name,
                        quantization_config=quant_config,
                        device_map="auto",
                        trust_remote_code=True,
                    )
                except ImportError:
                    logger.warning("bitsandbytes not available, loading without quantization")
                    self._model = AutoModelForCausalLM.from_pretrained(
                        self.model_name,
                        torch_dtype=torch.float16,
                        device_map="auto",
                        trust_remote_code=True,
                    )
            elif self.device == "cuda":
                self._model = AutoModelForCausalLM.from_pretrained(
                    self.model_name,
                    torch_dtype=torch.float16,
                    device_map="auto",
                    trust_remote_code=True,
                )
            else:
                self._model = AutoModelForCausalLM.from_pretrained(
                    self.model_name,
                    torch_dtype=torch.float16,
                    device_map="cpu",
                    low_cpu_mem_usage=True,
                    trust_remote_code=True,
                )

            self._loaded = True
            logger.info(f"Qwen model loaded on {self.device}")
            if hasattr(self._model, "num_parameters"):
                logger.info(f"Parameters: {self._model.num_parameters():,}")

        except ImportError as e:
            self._load_error = str(e)
            raise ImportError("transformers/torch not installed. pip install transformers torch")
        except Exception as e:
            self._load_error = str(e)
            logger.error(f"Failed to load Qwen model: {type(e).__name__}")
            raise RuntimeError(f"Failed to load model: {type(e).__name__}")

    @staticmethod
    def _strip_thinking_tags(text: str) -> str:
        if "<think>" in text and "</think>" in text:
            end = text.find("</think>")
            text = text[end + len("</think>") :]
        elif "<think>" in text:
            text = text.split("<think>", 1)[0]
        return text.strip()

    async def generate(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        top_p: Optional[float] = None,
        stop: Optional[list[str]] = None,
        **kwargs,
    ) -> str:
        self._load_model()

        import torch

        max_tokens = max_tokens or self.max_new_tokens
        temperature = temperature if temperature is not None else self.temperature
        top_p = top_p if top_p is not None else self.top_p

        messages = [{"role": "user", "content": prompt}]

        result = self._tokenizer.apply_chat_template(
            messages,
            tokenize=True,
            add_generation_prompt=True,
            enable_thinking=False,
            return_tensors="pt",
        )

        if hasattr(result, "input_ids"):
            input_ids = result["input_ids"].to(self._model.device)
            attention_mask = result["attention_mask"].to(self._model.device)
        else:
            input_ids = result.to(self._model.device)
            attention_mask = torch.ones_like(input_ids)

        with torch.no_grad():
            outputs = self._model.generate(
                input_ids,
                attention_mask=attention_mask,
                max_new_tokens=max_tokens,
                do_sample=temperature > 0,
                temperature=temperature,
                top_p=top_p,
                repetition_penalty=1.1,
            )

        generated = outputs[0][input_ids.shape[-1]:]
        response = self._tokenizer.decode(generated, skip_special_tokens=True)
        response = self._strip_thinking_tags(response)

        if stop:
            for stop_seq in stop:
                if stop_seq in response:
                    response = response[: response.index(stop_seq)]

        return response.strip()

    def count_tokens(self, text: str) -> int:
        self._load_model()
        return len(self._tokenizer.encode(text))

    def get_model_info(self) -> dict:
        info = {
            "provider": "qwen_local",
            "model": self.model_name,
            "device": self.device,
            "use_4bit": self.use_4bit,
            "loaded": self._loaded,
            "max_new_tokens": self.max_new_tokens,
            "temperature": self.temperature,
            "top_p": self.top_p,
        }
        if self._loaded and self._model and hasattr(self._model, "num_parameters"):
            info["parameters"] = self._model.num_parameters()
        if self._load_error:
            info["load_error"] = self._load_error
        return info

    def is_loaded(self) -> bool:
        return self._loaded


class MockLLMProvider(LLMProvider):
    """Mock LLM provider for testing."""

    def __init__(self, response: str = "This is a mock response. The LLM is not connected."):
        """Initialize mock provider.

        Args:
            response: Mock response to return.
        """
        self.response = response
        self._loaded = True

    async def generate(
        self,
        prompt: str,
        max_tokens: int = 4096,
        temperature: float = 0.1,
        top_p: float = 0.9,
        stop: Optional[list[str]] = None,
        **kwargs,
    ) -> str:
        """Return mock response.

        Args:
            prompt: Input prompt.
            max_tokens: Maximum tokens.
            temperature: Temperature.
            top_p: Top-p parameter.
            stop: Stop sequences.

        Returns:
            Mock response.
        """
        return self.response

    def count_tokens(self, text: str) -> int:
        """Count tokens (approximate).

        Args:
            text: Input text.

        Returns:
            Approximate token count.
        """
        return len(text.split())

    def get_model_info(self) -> dict:
        """Get model information.

        Returns:
            Dictionary with model info.
        """
        return {
            "provider": "mock",
            "model": "mock-model",
            "device": "cpu",
            "loaded": True,
        }

    def is_loaded(self) -> bool:
        """Check if provider is ready.

        Returns:
            True always for mock.
        """
        return True


def create_llm_provider(
    provider_type: Optional[str] = None,
    model_name: Optional[str] = None,
    device: Optional[str] = None,
    use_4bit: Optional[bool] = None,
    **kwargs,
) -> LLMProvider:
    """Factory function to create LLM provider.

    Args:
        provider_type: Provider type (qwen_local, huggingface, mock). If None, reads from env.
        model_name: Model name. If None, reads from env.
        device: Device. If None, reads from env.
        use_4bit: Use 4-bit quantization. If None, reads from env.
        **kwargs: Additional arguments for provider.

    Returns:
        LLMProvider instance.
    """
    import os

    if provider_type is None:
        provider_type = os.getenv("LLM_PROVIDER", "mock")

    if model_name is None:
        model_name = os.getenv("LLM_MODEL", "Qwen/Qwen3-1.7B")

    if device is None:
        device = os.getenv("LLM_DEVICE", "auto")

    if use_4bit is None:
        use_4bit = os.getenv("LOCAL_MODEL_4BIT", "true").lower() == "true"

    max_new_tokens = int(os.getenv("MAX_NEW_TOKENS", "2048"))
    temperature = float(os.getenv("TEMPERATURE", "0.7"))
    top_p = float(os.getenv("TOP_P", "0.9"))

    if provider_type == "qwen_local":
        return QwenLocalProvider(
            model_name=model_name,
            device=device,
            use_4bit=use_4bit,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
            **kwargs,
        )
    elif provider_type == "huggingface":
        return HuggingFaceLLMProvider(
            model_name=model_name,
            device=device,
            max_new_tokens=max_new_tokens,
            temperature=temperature,
            top_p=top_p,
            **kwargs,
        )
    else:
        return MockLLMProvider()
