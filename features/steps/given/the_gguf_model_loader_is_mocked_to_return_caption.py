from behave import given


@given('the GGUF model loader is mocked to return "{caption}"')
def step_impl(context, caption):
    context.mocked_gguf_caption = caption
