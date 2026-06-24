import os
import sys
import tempfile
import shutil
from unittest.mock import patch, MagicMock

# Dynamically mock llama_cpp module if it's not installed/compilable
try:
    import llama_cpp  # noqa: F401
except ImportError:
    mock_llama = MagicMock()
    sys.modules["llama_cpp"] = mock_llama

import joycaption.model  # noqa: F401

def before_scenario(context, scenario):
    # Create a temporary directory for file isolation
    context.temp_dir = tempfile.mkdtemp()
    context.original_cwd = os.getcwd()
    os.chdir(context.temp_dir)

    # Initialize run variables
    context.exit_code = None
    context.stdout = ""
    context.stderr = ""
    context.mocked_caption = "Mocked caption output"
    context.mocked_gguf_caption = "A GGUF generated caption"
    context.spy_loaded_model_id = None
    context.should_spy_model_id = False

    # Setup model and processor mocks
    # We patch LlavaForConditionalGeneration and AutoProcessor in joycaption.model
    context.mock_model_instance = MagicMock()

    # Mock model.generate to return a token list that when decoded returns the caption
    # Our mock processor will just return the mocked caption when decode is called.
    context.mock_processor_instance = MagicMock()
    context.mock_processor_instance.apply_chat_template.return_value = "Mocked Prompt"
    context.mock_processor_instance.return_value = {
        "input_ids": MagicMock(shape=[1, 5]),
        "pixel_values": MagicMock(),
    }

    def mock_decode(output_ids, **kwargs):
        return context.mocked_caption

    context.mock_processor_instance.tokenizer.decode = mock_decode
    context.mock_processor_instance.decode = mock_decode

    # Set up generator mock
    context.mock_model_instance.device = "cpu"
    context.mock_model_instance.generate.return_value = [[0] * 10]  # Mock token IDs

    # Spy loader hook
    def mock_from_pretrained_model(model_id, *args, **kwargs):
        if context.should_spy_model_id:
            context.spy_loaded_model_id = model_id
        return context.mock_model_instance

    def mock_from_pretrained_processor(model_id, *args, **kwargs):
        return context.mock_processor_instance

    # Mock llama_cpp.Llama for GGUF testing
    context.mock_llama_instance = MagicMock()
    def mock_create_chat_completion(messages, **kwargs):
        return {
            "choices": [
                {
                    "message": {
                        "content": context.mocked_gguf_caption
                    }
                }
            ]
        }
    context.mock_llama_instance.create_chat_completion = mock_create_chat_completion

    def mock_llama_init(*args, **kwargs):
        return context.mock_llama_instance

    # Start the patches
    context.patcher_model = patch(
        "joycaption.model.LlavaForConditionalGeneration.from_pretrained",
        side_effect=mock_from_pretrained_model,
    )
    context.patcher_processor = patch(
        "joycaption.model.AutoProcessor.from_pretrained",
        side_effect=mock_from_pretrained_processor,
    )
    context.patcher_llama = patch(
        "llama_cpp.Llama",
        side_effect=mock_llama_init,
    )

    context.patcher_model.start()
    context.patcher_processor.start()
    context.patcher_llama.start()


def after_scenario(context, scenario):
    # Stop patches
    context.patcher_model.stop()
    context.patcher_processor.stop()
    context.patcher_llama.stop()

    # Restore working directory and clean up
    os.chdir(context.original_cwd)
    if os.path.exists(context.temp_dir):
        shutil.rmtree(context.temp_dir)
