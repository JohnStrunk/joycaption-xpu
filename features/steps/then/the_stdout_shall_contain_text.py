from behave import then


@then('the stdout shall contain "{text}"')
def step_impl(context, text):
    assert text in context.stdout, (
        f"Expected stdout to contain '{text}', but got: {context.stdout}"
    )
