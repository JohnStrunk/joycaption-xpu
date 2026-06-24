from behave import given


@given('a text file named "{filename}" containing "{content}"')
def step_impl(context, filename, content):
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
