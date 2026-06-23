from behave import then
import os


@then('the content of "{filename}" shall be "{content}"')
def step_impl(context, filename, content):
    found_path = None
    for root, dirs, files in os.walk("."):
        if filename in files:
            found_path = os.path.join(root, filename)
            break

    assert found_path is not None, (
        f"Could not find file '{filename}' in the temporary workspace."
    )
    with open(found_path, "r") as f:
        actual_content = f.read().strip()
    assert actual_content == content, (
        f"Expected file content '{content}', but got '{actual_content}'."
    )
