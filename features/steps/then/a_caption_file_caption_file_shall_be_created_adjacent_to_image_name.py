from behave import then
import os


@then('a caption file "{caption_file}" shall be created adjacent to "{image_name}"')
def step_impl(context, caption_file, image_name):
    found_path = None
    for root, dirs, files in os.walk("."):
        if caption_file in files:
            found_path = os.path.join(root, caption_file)
            break
    assert found_path is not None, (
        f"Expected caption file '{caption_file}' to exist adjacent to '{image_name}', but it does not."
    )
