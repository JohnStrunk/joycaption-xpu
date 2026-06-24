# JoyCaption CLI (Intel Arc GPU/XPU support)

A command-line interface for captioning images using the **JoyCaption Beta
One** model. This implementation is optimized to run locally on Intel GPUs
(such as Intel Arc integrated/discrete GPUs with 16GB VRAM) using PyTorch XPU,
as well as CUDA and CPU.

---

## Installation

This project is managed using `uv`.

### Prerequisite

- Ensure you have the latest **Intel Graphics Driver** installed to support Intel
  GPU (XPU) acceleration.
- No additional SDKs or compilation toolchains (like MSVC, CMake, or oneAPI
  Base Toolkit) are required for standard PyTorch/Transformers execution.

### Setup

Clone the repository and synchronize the environment:

```bash
uv sync
```

### Optional GGUF Support

To load local `.gguf` and `.mmproj` files, you will need to compile or download
`llama-cpp-python`. You can install it as a package extra:

```bash
uv pip install .[gguf]
```

_(Note: Compiling `llama-cpp-python` on Windows requires Visual Studio C++
build tools.)_

---

## Recommended Model Options

The official model natively runs in `bfloat16` and is the recommended and
safest model to use on Intel Arc GPUs.

While FP8-quantized Hugging Face models (like `NeoChen1024/...-FP8-Dynamic`)
appear smaller on disk, **they are not recommended for Intel Arc GPUs**. Because
PyTorch XPU lacks native FP8 execution kernels for that format, the model must
be dynamically decompressed to `bfloat16` in memory. This dynamic decompression
peaks at **>24 GB of RAM**, causing system OOM and crashes on 32 GB RAM systems.

| Model ID | Description | Precision | VRAM Req. | Recommended |
| :--- | :--- | :--- | :--- | :--- |
| `fancyfeast/llama-joycaption-beta-one-hf-llava` | Official model | `bfloat16` | ~16 GB | **Yes (Default)** |
| `NeoChen1024/llama-joycaption-beta-one-hf-llava-FP8-Dynamic` | Dynamic FP8 | `float8` | ~8.6 GB | No (causes OOM) |

---

## Usage Instructions

### 1. Caption a Single Image

Run the CLI on an image. By default, it uses the official `bfloat16` model
which is automatically loaded with a memory-safe CPU/XPU split (LLM on XPU,
vision components on CPU) to fit comfortably within 16 GB VRAM and 32 GB
system RAM:

```bash
uv run joycaption-cli --input path/to/image.jpg
```

This will print the caption to the console and save it as a text file named
`image.txt` adjacent to the image.

### 2. Batch Caption a Directory of Images

Point the `--input` flag to a folder. It will walk the directory and caption
all supported formats (`.jpg`, `.jpeg`, `.png`, `.webp`, `.bmp`), skipping
non-image files:

```bash
uv run joycaption-cli --input path/to/dataset/
```

### 3. Customizing Parameters

You can customize the generation prompt, temperature, nucleus sampling (`top_p`),
precision (`dtype`), and output location:

```bash
uv run joycaption-cli \
  --input path/to/image.jpg \
  --output-dir path/to/captions/ \
  --prompt "Write a short, descriptive caption focusing on the subjects." \
  --temperature 0.5 \
  --top-p 0.95 \
  --max-new-tokens 150 \
  --dtype bfloat16
```

### 4. Running with GGUF Models (Optional)

If you have installed `llama-cpp-python`, you can run captioning using local
GGUF models:

```bash
uv run joycaption-cli \
  --input path/to/image.jpg \
  --gguf-path path/to/model.gguf \
  --mmproj-path path/to/mmproj.gguf
```

---

## Running Verification Tests

To run the automated BDD feature tests:

```bash
uv run behave
```
