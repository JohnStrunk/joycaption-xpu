import torch
from transformers import AutoProcessor, LlavaForConditionalGeneration


def load_model_and_processor(model_id: str, device: str, dtype: str):
    """
    Loads the JoyCaption Beta One processor and model on the target device with selected precision.
    """
    # 1. Determine torch dtype
    if dtype == "bfloat16":
        torch_dtype = torch.bfloat16
    elif dtype == "float16":
        torch_dtype = torch.float16
    elif dtype == "float32":
        torch_dtype = torch.float32
    else:
        # Default fallback logic
        torch_dtype = (
            torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
        )

    # 2. Load processor
    processor = AutoProcessor.from_pretrained(model_id)

    # 3. Load model
    if device == "xpu":
        # Load model on CPU first, then transfer to XPU device to manage memory cleanly
        model = LlavaForConditionalGeneration.from_pretrained(
            model_id, torch_dtype=torch_dtype, low_cpu_mem_usage=True
        )
        model = model.to("xpu")
    else:
        # For standard CUDA/CPU devices
        model = LlavaForConditionalGeneration.from_pretrained(
            model_id,
            torch_dtype=torch_dtype,
            device_map="auto" if device == "cuda" else None,
            low_cpu_mem_usage=True,
        )
        if device == "cpu":
            model = model.to("cpu")

    model.eval()
    return model, processor
