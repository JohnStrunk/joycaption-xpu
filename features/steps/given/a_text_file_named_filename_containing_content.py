from behave import given
import os


@given('a text file named "{filename}" containing "{content}"')
def step_impl(context, filename, content):
    parent = os.path.dirname(filename)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(filename, "w", encoding="utf-8") as f:
        f.write(content)
