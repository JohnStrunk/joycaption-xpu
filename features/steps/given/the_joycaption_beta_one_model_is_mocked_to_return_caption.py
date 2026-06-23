from behave import given


@given('the JoyCaption Beta One model is mocked to return "{caption}"')
def step_impl(context, caption):
    context.mocked_caption = caption
