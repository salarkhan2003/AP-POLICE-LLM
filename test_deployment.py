"""Deployment smoke test — verifies CUDA, model loading, generation, DB, and RAG.

Run after deployment:
    python test_deployment.py              # quick mode (mock provider)
    python test_deployment.py --live       # live mode (loads real Qwen model)
    python test_deployment.py --live --db  # also test DB connectivity
"""

import os
import sys
import time
import argparse
import logging

logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s")
logger = logging.getLogger("deploy-test")

PASS = "\033[92m[PASS]\033[0m"
FAIL = "\033[91m[FAIL]\033[0m"
SKIP = "\033[93m[SKIP]\033[0m"
results = []


def _record(name: str, ok: bool, msg: str = ""):
    tag = PASS if ok else FAIL
    results.append((name, ok))
    logger.info(f"{tag} {name}" + (f"  ({msg})" if msg else ""))


# ── 1. CUDA check ────────────────────────────────────────────────
def test_cuda():
    try:
        import torch
        if torch.cuda.is_available():
            name = torch.cuda.get_device_name(0)
            vram = torch.cuda.get_device_properties(0).total_memory / 1e9
            _record("CUDA available", True, f"{name}  {vram:.1f} GB")
        else:
            _record("CUDA available", False, "torch.cuda.is_available() returned False")
    except ImportError:
        _record("CUDA available", False, "torch not installed")


# ── 2. bitsandbytes check ────────────────────────────────────────
def test_bitsandbytes():
    try:
        import bitsandbytes
        _record("bitsandbytes importable", True, f"version={bitsandbytes.__version__}")
    except ImportError:
        _record("bitsandbytes importable", False, "pip install bitsandbytes")


# ── 3. transformers + accelerate check ───────────────────────────
def test_transformers():
    try:
        import transformers
        _record("transformers importable", True, f"version={transformers.__version__}")
    except ImportError:
        _record("transformers importable", False, "pip install transformers")
    try:
        import accelerate
        _record("accelerate importable", True, f"version={accelerate.__version__}")
    except ImportError:
        _record("accelerate importable", False, "pip install accelerate")


# ── 4. sentence-transformers check ──────────────────────────────
def test_sentence_transformers():
    try:
        import sentence_transformers
        _record("sentence-transformers importable", True, f"version={sentence_transformers.__version__}")
    except ImportError:
        _record("sentence-transformers importable", False, "pip install sentence-transformers")


# ── 5. asyncpg check ────────────────────────────────────────────
def test_asyncpg():
    try:
        import asyncpg
        _record("asyncpg importable", True)
    except ImportError:
        _record("asyncpg importable", False, "pip install asyncpg")


# ── 6. pgvector check ───────────────────────────────────────────
def test_pgvector():
    try:
        import pgvector
        _record("pgvector importable", True)
    except ImportError:
        _record("pgvector importable", False, "pip install pgvector")


# ── 7. HF_HOME / cache directory ────────────────────────────────
def test_hf_home():
    hf_home = os.getenv("HF_HOME", "./hf_cache")
    if os.path.isdir(hf_home):
        _record("HF_HOME directory exists", True, hf_home)
    else:
        _record("HF_HOME directory exists", False, f"{hf_home} does not exist")


# ── 8. Qwen model loading + generation (live mode only) ──────────
def test_qwen_live():
    try:
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        model_name = os.getenv("LLM_MODEL", "Qwen/Qwen3-1.7B")
        use_4bit = os.getenv("LOCAL_MODEL_4BIT", "true").lower() == "true"
        device = "cuda" if torch.cuda.is_available() else "cpu"

        logger.info(f"Loading tokenizer: {model_name}")
        t0 = time.time()
        tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
        if tokenizer.pad_token is None:
            tokenizer.pad_token = tokenizer.eos_token
        _record("Tokenizer loaded", True, f"{time.time()-t0:.1f}s")

        logger.info(f"Loading model: {model_name}  device={device}  4bit={use_4bit}")
        t0 = time.time()
        if device == "cuda" and use_4bit:
            from bitsandbytes import BitsAndBytesConfig
            quant = BitsAndBytesConfig(
                load_in_4bit=True,
                bnb_4bit_quant_type="nf4",
                bnb_4bit_compute_dtype=torch.float16,
                bnb_4bit_use_double_quant=True,
            )
            model = AutoModelForCausalLM.from_pretrained(
                model_name, quantization_config=quant, device_map="auto", trust_remote_code=True,
            )
        else:
            model = AutoModelForCausalLM.from_pretrained(
                model_name, torch_dtype=torch.float16, device_map=device, trust_remote_code=True,
            )
        _record("Model loaded", True, f"{time.time()-t0:.1f}s  params={model.num_parameters():,}")

        # Generate
        messages = [{"role": "user", "content": "What is an FIR?"}]
        inputs = tokenizer.apply_chat_template(
            messages, tokenize=True, add_generation_prompt=True, enable_thinking=False, return_tensors="pt",
        )
        if hasattr(inputs, "input_ids"):
            input_ids = inputs["input_ids"].to(model.device)
            attention_mask = inputs["attention_mask"].to(model.device)
        else:
            input_ids = inputs.to(model.device)
            attention_mask = torch.ones_like(input_ids)

        t0 = time.time()
        with torch.no_grad():
            outputs = model.generate(
                input_ids, attention_mask=attention_mask, max_new_tokens=128,
                do_sample=True, temperature=0.7, top_p=0.9, repetition_penalty=1.1,
            )
        gen_tokens = outputs[0][input_ids.shape[-1]:]
        response = tokenizer.decode(gen_tokens, skip_special_tokens=True)
        elapsed = time.time() - t0
        tokens_per_sec = len(gen_tokens) / elapsed if elapsed > 0 else 0
        _record("Generation succeeded", True, f"{elapsed:.1f}s  {tokens_per_sec:.1f} tok/s")
        logger.info(f"  Response: {response[:200]}")

        # Clean up
        del model, tokenizer
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    except Exception as e:
        _record("Qwen live test", False, f"{type(e).__name__}: {e}")


# ── 9. DB connectivity (live mode only) ─────────────────────────
def test_db_live():
    import asyncio

    async def _check():
        try:
            import asyncpg
            db_url = os.getenv("DATABASE_URL", "postgresql+asyncpg://ap_user:ap_password@localhost:5432/ap_police_llm")
            conn_str = db_url.replace("+asyncpg", "")
            conn = await asyncpg.connect(conn_str, timeout=5)
            version = await conn.fetchval("SELECT version()")
            has_vector = await conn.fetchval("SELECT EXISTS(SELECT 1 FROM pg_extension WHERE extname='vector')")
            await conn.close()
            _record("DB connectivity", True, version.split(",")[0])
            _record("pgvector extension", bool(has_vector), "installed" if has_vector else "NOT installed")
        except Exception as e:
            _record("DB connectivity", False, str(e))

    asyncio.run(_check())


# ── main ─────────────────────────────────────────────────────────
def main():
    parser = argparse.ArgumentParser(description="Deployment smoke test")
    parser.add_argument("--live", action="store_true", help="Load real Qwen model (slow)")
    parser.add_argument("--db", action="store_true", help="Test database connectivity")
    args = parser.parse_args()

    logger.info("=== AP Police LLM — Deployment Smoke Test ===")
    test_cuda()
    test_bitsandbytes()
    test_transformers()
    test_sentence_transformers()
    test_asyncpg()
    test_pgvector()
    test_hf_home()

    if args.live:
        test_qwen_live()
    else:
        logger.info(f"{SKIP} Skipping live model test (use --live to enable)")

    if args.db:
        test_db_live()
    else:
        logger.info(f"{SKIP} Skipping DB test (use --db to enable)")

    # Summary
    passed = sum(1 for _, ok in results if ok)
    failed = sum(1 for _, ok in results if not ok)
    logger.info(f"\n{'='*50}")
    logger.info(f"Results: {passed} passed, {failed} failed, {len(results)} total")
    if failed > 0:
        logger.info("Failed tests:")
        for name, ok in results:
            if not ok:
                logger.info(f"  - {name}")
        sys.exit(1)
    else:
        logger.info("All checks passed.")
        sys.exit(0)


if __name__ == "__main__":
    main()
