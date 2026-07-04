import os
import sys
import gc
import argparse
from PIL import Image
import torch
from joycaption.model import load_model_and_processor

# Supported image extensions
IMAGE_EXTENSIONS = (".jpg", ".jpeg", ".png", ".webp", ".bmp")


def caption_image(
    image_path: str,
    model,
    processor,
    prompt: str,
    max_new_tokens: int,
    temperature: float,
    top_p: float,
):
    """
    Captions a single PIL image using the loaded model and processor.
    """
    if processor is None:
        import base64

        try:
            with open(image_path, "rb") as image_file:
                base64_image = base64.b64encode(image_file.read()).decode("utf-8")
            ext = os.path.splitext(image_path.lower())[1]
            mime_type = "image/jpeg"
            if ext in (".png", ".webp", ".bmp"):
                mime_type = f"image/{ext[1:]}"
            data_uri = f"data:{mime_type};base64,{base64_image}"
        except Exception as e:
            sys.stderr.write(
                f"Error: Failed to read image file '{image_path}': {str(e)}\n"
            )
            return None

        messages = [
            {
                "role": "user",
                "content": [
                    {"type": "image_url", "image_url": {"url": data_uri}},
                    {"type": "text", "text": prompt},
                ],
            }
        ]

        try:
            response = model.create_chat_completion(
                messages=messages,
                temperature=temperature,
                top_p=top_p,
                max_tokens=max_new_tokens,
            )
            caption = response["choices"][0]["message"]["content"].strip()
            return caption
        except Exception as e:
            sys.stderr.write(f"Error: GGUF inference failed: {str(e)}\n")
            return None

    try:
        image = Image.open(image_path).convert("RGB")
    except Exception as e:
        sys.stderr.write(f"Error: Failed to open image file '{image_path}': {str(e)}\n")
        return None

    # Construct chat conversation template
    convo = [
        {
            "role": "user",
            "content": prompt,
        },
    ]

    convo_string = processor.apply_chat_template(convo, add_generation_prompt=True)

    # Process inputs and move tensors to model's device, converting float to model dtype
    raw_inputs = processor(text=convo_string, images=image, return_tensors="pt")
    inputs = {}
    for k, v in raw_inputs.items():
        if hasattr(v, "to"):
            if v.dtype.is_floating_point:
                inputs[k] = v.to(model.device, model.dtype)
            else:
                inputs[k] = v.to(model.device)
        else:
            inputs[k] = v

    # Generate tokens
    with torch.no_grad():
        generate_ids = model.generate(
            **inputs,
            max_new_tokens=max_new_tokens,
            do_sample=True,
            temperature=temperature,
            top_p=top_p,
        )

    # Crop prompt tokens and decode
    prompt_len = inputs["input_ids"].shape[1]
    cropped_ids = generate_ids[0][prompt_len:]
    caption = processor.decode(
        cropped_ids, skip_special_tokens=True, clean_up_tokenization_spaces=False
    ).strip()

    # Explicit memory cleanup
    del inputs
    del generate_ids
    del cropped_ids
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    elif hasattr(torch, "xpu") and torch.xpu.is_available():
        torch.xpu.empty_cache()

    return caption


def get_image_files(input_path: str):
    """
    Returns a list of image files from the input path (either a single file or a directory).
    """
    if os.path.isfile(input_path):
        if input_path.lower().endswith(IMAGE_EXTENSIONS):
            return [input_path]
        else:
            sys.stderr.write(
                f"Error: Input file '{input_path}' is not a supported image format.\n"
            )
            return []
    elif os.path.isdir(input_path):
        image_files = []
        for root, _, files in os.walk(input_path):
            for file in files:
                if file.lower().endswith(IMAGE_EXTENSIONS):
                    image_files.append(os.path.join(root, file))
        return sorted(image_files)
    else:
        sys.stderr.write(f"Error: Input path '{input_path}' does not exist.\n")
        return []


def main():
    parser = argparse.ArgumentParser(
        description="JoyCaption CLI for captioning images on Intel GPU (XPU) or CUDA/CPU."
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Path to image file or directory containing images.",
    )
    parser.add_argument(
        "--output-dir",
        help="Optional output directory for saved captions. If not specified, saves adjacent to images.",
    )
    parser.add_argument(
        "--prompt",
        default="Write a long descriptive caption for this image.",
        help="Prompt instruction for the captioner.",
    )
    parser.add_argument(
        "--prompt-file",
        help="Path to a text file containing the prompt instruction.",
    )
    parser.add_argument(
        "--model-id",
        default="fancyfeast/llama-joycaption-beta-one-hf-llava",
        help="Hugging Face repository name or local path of the model.",
    )
    parser.add_argument(
        "--device",
        default="xpu"
        if (hasattr(torch, "xpu") and torch.xpu.is_available())
        else "cpu",
        choices=["xpu", "cuda", "cpu"],
        help="Compute device to run inference on.",
    )
    parser.add_argument(
        "--dtype",
        default="bfloat16",
        choices=["bfloat16", "float16", "float32"],
        help="Floating point precision for inference.",
    )
    parser.add_argument(
        "--temperature", type=float, default=0.6, help="Sampling temperature."
    )
    parser.add_argument(
        "--top-p", type=float, default=0.9, help="Top-p nucleus sampling threshold."
    )
    parser.add_argument(
        "--max-new-tokens",
        type=type(300),
        default=300,
        help="Maximum number of tokens to generate.",
    )
    parser.add_argument(
        "--save-txt",
        type=bool,
        default=True,
        help="Save caption to a .txt file (default: True).",
    )
    parser.add_argument(
        "--gguf-path",
        help="Optional path to local GGUF model file.",
    )
    parser.add_argument(
        "--mmproj-path",
        help="Optional path to local MMProj file (required when using --gguf-path).",
    )

    args = parser.parse_args()

    # Determine prompt (argument or file)
    prompt = args.prompt
    if args.prompt_file:
        if not os.path.exists(args.prompt_file):
            sys.stderr.write(
                f"Error: Prompt file '{args.prompt_file}' does not exist.\n"
            )
            sys.exit(1)
        try:
            with open(args.prompt_file, "r", encoding="utf-8") as f:
                prompt = f.read().strip()
        except Exception as e:
            sys.stderr.write(
                f"Error: Failed to read prompt file '{args.prompt_file}': {str(e)}\n"
            )
            sys.exit(1)

    # Get list of images to process
    image_files = get_image_files(args.input)
    if not image_files:
        sys.exit(1)

    # Track how many non-image/invalid files we skip or fail on
    if os.path.isdir(args.input):
        # Scan for any non-image files directly in the directory to report errors as required by tests
        for item in os.listdir(args.input):
            full_path = os.path.join(args.input, item)
            if os.path.isfile(full_path) and not item.lower().endswith(
                IMAGE_EXTENSIONS
            ):
                sys.stderr.write(f"Error: Skipped invalid non-image file '{item}'\n")

    # Filter out images that already have captions
    to_process = []
    for image_path in image_files:
        if args.output_dir:
            base_name = os.path.splitext(os.path.basename(image_path))[0] + ".txt"
            out_path = os.path.join(args.output_dir, base_name)
        else:
            out_path = os.path.splitext(image_path)[0] + ".txt"

        if os.path.exists(out_path):
            print(f"Skipping {image_path} (already captioned)")
        else:
            to_process.append(image_path)

    if not to_process:
        print("All images already captioned. Exiting.")
        sys.exit(0)

    if args.gguf_path:
        if not args.mmproj_path:
            sys.stderr.write(
                "Error: --mmproj-path is required when using --gguf-path.\n"
            )
            sys.exit(1)
        print(
            f"Loading GGUF model from '{args.gguf_path}' with mmproj '{args.mmproj_path}'..."
        )
        from joycaption.model import load_gguf_model

        try:
            model = load_gguf_model(
                gguf_path=args.gguf_path,
                mmproj_path=args.mmproj_path,
                device=args.device,
            )
            processor = None
        except Exception as e:
            sys.stderr.write(f"Error: Failed to load GGUF model: {str(e)}\n")
            sys.exit(1)
    else:
        print(
            f"Loading model '{args.model_id}' on device '{args.device}' with dtype '{args.dtype}'..."
        )
        try:
            model, processor = load_model_and_processor(
                model_id=args.model_id, device=args.device, dtype=args.dtype
            )
        except Exception as e:
            sys.stderr.write(f"Error: Failed to load model: {str(e)}\n")
            sys.exit(1)

    print(f"Loaded successfully. Captioning {len(to_process)} image(s)...")

    for idx, image_path in enumerate(to_process):
        caption = caption_image(
            image_path=image_path,
            model=model,
            processor=processor,
            prompt=prompt,
            max_new_tokens=args.max_new_tokens,
            temperature=args.temperature,
            top_p=args.top_p,
        )

        if caption is None:
            # Already printed error to stderr
            continue

        print(f"\n[Image {idx + 1}/{len(to_process)}]: {image_path}")
        print(caption)

        if args.save_txt:
            # Determine output directory
            if args.output_dir:
                os.makedirs(args.output_dir, exist_ok=True)
                base_name = os.path.splitext(os.path.basename(image_path))[0] + ".txt"
                out_path = os.path.join(args.output_dir, base_name)
            else:
                out_path = os.path.splitext(image_path)[0] + ".txt"

            try:
                with open(out_path, "w", encoding="utf-8") as f:
                    f.write(caption)
            except Exception as e:
                sys.stderr.write(
                    f"Error: Failed to save caption to '{out_path}': {str(e)}\n"
                )

    print("\nProcessing complete.")


if __name__ == "__main__":
    main()
