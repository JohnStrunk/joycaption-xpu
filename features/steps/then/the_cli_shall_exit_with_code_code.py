from behave import then


@then("the CLI shall exit with code {code}")
def step_impl(context, code):
    expected_code = int(code)
    assert context.exit_code == expected_code, (
        f"Expected exit code {expected_code}, but got {context.exit_code}. Stderr: {context.stderr}"
    )
