from behave import then


@then("the model or processor shall not have been called")
def step_impl(context):
    hf_called = context.mock_processor_instance.apply_chat_template.called
    mock_func = context.mock_llama_instance.create_chat_completion
    gguf_called = hasattr(mock_func, "called") and mock_func.called

    assert not hf_called, "HF processor was called, but should not have been."
    assert not gguf_called, "GGUF model was called, but should not have been."
