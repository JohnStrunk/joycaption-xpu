import torch
from transformers import AutoProcessor, LlavaForConditionalGeneration


def load_gguf_model(gguf_path: str, mmproj_path: str, device: str):
    """
    Loads a GGUF vision model using llama-cpp-python.
    """
    try:
        from llama_cpp import Llama
    except ImportError as e:
        raise ImportError(
            "The 'llama-cpp-python' library is required to load GGUF models. "
            "Please install it using: pip install llama-cpp-python"
        ) from e

    # Determine GPU layers to offload. -1 offloads all layers to the GPU.
    n_gpu_layers = -1 if device in ("xpu", "cuda") else 0

    model = Llama(
        model_path=gguf_path,
        mmproj=mmproj_path,
        n_ctx=4096,
        n_gpu_layers=n_gpu_layers,
        verbose=False,
    )
    return model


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
        # Monkeypatch transformers caching_allocator_warmup to avoid OOM on Windows Level-Zero limits
        import transformers.modeling_utils

        transformers.modeling_utils.caching_allocator_warmup = lambda *args, **kwargs: (
            None
        )

        device_idx = (
            torch.xpu.current_device()
            if hasattr(torch.xpu, "current_device")
            else 0
        )
        device_str = f"xpu:{device_idx}"

        # Load entirely on CPU first to prevent dynamic decompression OOM and meta tensor issues
        model = LlavaForConditionalGeneration.from_pretrained(
            model_id,
            torch_dtype=torch_dtype,
            low_cpu_mem_usage=True,
        )

        # Move the text LLM components (which take ~16 GB) to XPU
        print(f"Moving language model and lm_head to {device_str}...")
        model.model.language_model.to(device_str)
        model.lm_head.to(device_str)

        # Wrap vision tower forward pass to automatically move input tensors to CPU
        original_vision_forward = model.model.vision_tower.forward

        def custom_vision_forward(*args, **kwargs):
            cpu_args = [
                arg.to("cpu") if isinstance(arg, torch.Tensor) else arg
                for arg in args
            ]
            cpu_kwargs = {
                k: v.to("cpu") if isinstance(v, torch.Tensor) else v
                for k, v in kwargs.items()
            }
            return original_vision_forward(*cpu_args, **cpu_kwargs)

        model.model.vision_tower.forward = custom_vision_forward

        # Wrap projector forward pass to run on CPU and automatically move output tensors to XPU
        original_projector_forward = model.model.multi_modal_projector.forward

        def custom_projector_forward(*args, **kwargs):
            cpu_args = [
                arg.to("cpu") if isinstance(arg, torch.Tensor) else arg
                for arg in args
            ]
            cpu_kwargs = {
                k: v.to("cpu") if isinstance(v, torch.Tensor) else v
                for k, v in kwargs.items()
            }
            output = original_projector_forward(*cpu_args, **cpu_kwargs)
            return output.to(device_str, dtype=torch_dtype)

        model.model.multi_modal_projector.forward = custom_projector_forward

        # Monkeypatch model.device property to return the xpu device
        type(model).device = property(lambda self: torch.device(device_str))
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
