# JoyCaption CLI (Intel Arc GPU/XPU support)

A command-line interface for captioning images using the **JoyCaption Beta One** model. This implementation is optimized to run locally on Intel GPUs (such as Intel Arc integrated/discrete GPUs with 16GB VRAM) using PyTorch XPU, as well as CUDA and CPU.

---

## Installation

This project is managed using `uv`.

### Prerequisite
* Ensure you have the latest **Intel Graphics Driver** installed to support Intel GPU (XPU) acceleration.
* No additional SDKs or compilation toolchains (like MSVC, CMake, or oneAPI Base Toolkit) are required for standard PyTorch/Transformers execution.

### Setup
Clone the repository and synchronize the environment:
```bash
uv sync
```

### Optional GGUF Support
To load local `.gguf` and `.mmproj` files, you will need to compile or download `llama-cpp-python`. You can install it as a package extra:
```bash
uv pip install .[gguf]
```
*(Note: Compiling `llama-cpp-python` on Windows requires Visual Studio C++ build tools.)*

---

## Recommended Model Options

Because the official model requires ~17GB of VRAM in half-precision (`float16`/`bfloat16`), running it on 16GB VRAM cards may exceed physical memory. Using pre-quantized Hugging Face checkpoints is highly recommended:

| Model ID | Description | Precision | VRAM Req. |
| :--- | :--- | :--- | :--- |
| `fancyfeast/llama-joycaption-beta-one-hf-llava` | Official model checkpoint | `bfloat16`/`float16` | ~17 GB |
| `NeoChen1024/llama-joycaption-beta-one-hf-llava-FP8-Dynamic` | Pre-quantized (Dynamic FP8) | `float8` | ~8.6 GB |
| `NeoChen1024/llama-joycaption-beta-one-hf-llava-FP8-Static` | Pre-quantized (Static FP8) | `float8` | ~8.6 GB |

*   **FP8-Dynamic (Recommended):** Fits comfortably on 16GB (and even 12GB) GPUs. Runs entirely in Python with no compiler setup.

---

## Usage Instructions

### 1. Caption a Single Image
Run the CLI on an image. By default, it runs on `xpu` (if an Intel GPU is detected) or `cpu`:
```bash
uv run joycaption-cli --input path/to/image.jpg
```
This will print the caption to the console and save it as a text file named `image.txt` adjacent to the image.

### 2. Caption using a Low-VRAM Quantized Model (Recommended)
Pass the Hugging Face ID of the FP8 model:
```bash
uv run joycaption-cli --input path/to/image.jpg --model-id NeoChen1024/llama-joycaption-beta-one-hf-llava-FP8-Dynamic
```

### 3. Batch Caption a Directory of Images
Point the `--input` flag to a folder. It will walk the directory and caption all supported formats (`.jpg`, `.jpeg`, `.png`, `.webp`, `.bmp`), skipping non-image files:
```bash
uv run joycaption-cli --input path/to/dataset/
```

### 4. Customizing Parameters
You can customize the generation prompt, temperature, nucleus sampling (`top_p`), precision (`dtype`), and output location:
```bash
uv run joycaption-cli \
  --input path/to/image.jpg \
  --output-dir path/to/captions/ \
  --prompt "Write a short, descriptive caption focusing on the subjects." \
  --temperature 0.5 \
  --top-p 0.95 \
  --max-new-tokens 150 \
  --dtype float16
```

### 5. Running with GGUF Models (Optional)
If you have installed `llama-cpp-python`, you can run captioning using local GGUF models:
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
