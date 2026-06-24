from behave import then


@then('the stderr shall contain "{text}"')
def step_impl(context, text):
    assert text in context.stderr, (
        f"Expected stderr to contain '{text}', but got: {context.stderr}"
    )
