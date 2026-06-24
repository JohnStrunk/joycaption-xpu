from behave import then


@then('the model or processor shall have been called with prompt "{prompt}"')
def step_impl(context, prompt):
    hf_called = False
    if context.mock_processor_instance.apply_chat_template.called:
        call_args_list = (
            context.mock_processor_instance.apply_chat_template.call_args_list
        )
        for call_args in call_args_list:
            args, kwargs = call_args
            convo = kwargs.get("conversation")
            if convo is None and len(args) > 0:
                convo = args[0]
            if convo is not None:
                for message in convo:
                    if (
                        message.get("role") == "user"
                        and message.get("content") == prompt
                    ):
                        hf_called = True
                        break

    gguf_called = False
    mock_func = context.mock_llama_instance.create_chat_completion
    if hasattr(mock_func, "called") and mock_func.called:
        call_args_list = mock_func.call_args_list
        for call_args in call_args_list:
            args, kwargs = call_args
            messages = kwargs.get("messages")
            if messages is None and len(args) > 0:
                messages = args[0]
            if messages is not None:
                for message in messages:
                    if message.get("role") == "user":
                        content = message.get("content")
                        if isinstance(content, list):
                            for part in content:
                                if (
                                    part.get("type") == "text"
                                    and part.get("text") == prompt
                                ):
                                    gguf_called = True
                                    break
                        elif isinstance(content, str) and content == prompt:
                            gguf_called = True
                            break

    assert hf_called or gguf_called, (
        f"Prompt '{prompt}' was not passed to HF processor or GGUF model."
    )
