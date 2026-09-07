"""Local Qwen3-1.7B test — 4-bit quantized, CUDA with CPU fallback.

Usage:
    python test_qwen.py
"""

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig

MODEL = "Qwen/Qwen3-1.7B"


def load_model():
    device = "cuda" if torch.cuda.is_available() else "cpu"
    compute_dtype = torch.float16 if device == "cuda" else torch.float32

    print(f"Device: {device}")
    print(f"Loading model: {MODEL}")

    tokenizer = AutoTokenizer.from_pretrained(MODEL, trust_remote_code=True)

    if device == "cuda":
        quant_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=compute_dtype,
            bnb_4bit_use_double_quant=True,
        )
        model = AutoModelForCausalLM.from_pretrained(
            MODEL,
            quantization_config=quant_config,
            device_map="auto",
            trust_remote_code=True,
        )
    else:
        model = AutoModelForCausalLM.from_pretrained(
            MODEL,
            dtype=torch.float16,
            device_map="cpu",
            low_cpu_mem_usage=True,
            trust_remote_code=True,
        )

    return model, tokenizer, device


def generate_response(model, tokenizer, prompt, device):
    messages = [{"role": "user", "content": prompt}]

    result = tokenizer.apply_chat_template(
        messages,
        tokenize=True,
        add_generation_prompt=True,
        enable_thinking=False,
        return_tensors="pt",
    )

    if hasattr(result, "input_ids"):
        input_ids = result["input_ids"].to(model.device)
        attention_mask = result["attention_mask"].to(model.device)
    else:
        input_ids = result.to(model.device)
        attention_mask = torch.ones_like(input_ids)

    with torch.no_grad():
        outputs = model.generate(
            input_ids,
            attention_mask=attention_mask,
            max_new_tokens=512,
            do_sample=True,
            temperature=0.7,
            top_p=0.9,
            repetition_penalty=1.1,
        )

    generated = outputs[0][input_ids.shape[-1]:]
    response = tokenizer.decode(generated, skip_special_tokens=True)

    response = strip_thinking_tags(response)
    return response.strip()


def strip_thinking_tags(text):
    if "<think>" in text and "</think>" in text:
        end = text.find("</think>")
        text = text[end + len("</think>") :]
    elif "<think>" in text:
        text = text.split("<think>", 1)[0]
    return text.strip()


def main():
    print("=" * 60)
    print("Qwen3-1.7B Local Test")
    print("=" * 60)

    model, tokenizer, device = load_model()

    if hasattr(model, "num_parameters"):
        print(f"Parameters: {model.num_parameters():,}")

    prompt = "Explain what an FIR is in Indian policing in 3 simple sentences."
    print(f"\nPrompt: {prompt}")
    print("Generating...\n")

    response = generate_response(model, tokenizer, prompt, device)

    print("--- QWEN RESPONSE ---")
    print(response)
    print("---------------------")


if __name__ == "__main__":
    main()
