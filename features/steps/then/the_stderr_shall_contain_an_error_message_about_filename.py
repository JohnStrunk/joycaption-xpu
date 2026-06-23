from behave import then


@then('the stderr shall contain an error message about "{filename}"')
def step_impl(context, filename):
    assert filename in context.stderr, (
        f"Expected stderr to contain error about '{filename}', but got: {context.stderr}"
    )
