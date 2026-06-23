from behave import then
import os


@then('no caption file "{file1}" or "{file2}" shall be created')
def step_impl(context, file1, file2):
    for root, dirs, files in os.walk("."):
        # Since "notes.txt" is the input file, it should exist but must not have been
        # overwritten by the CLI (its contents must remain "This is not an image file.")
        if file1 in files:
            file1_path = os.path.join(root, file1)
            with open(file1_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
            assert content == "This is not an image file.", (
                f"Expected '{file1}' to remain an un-captioned text file, "
                f"but its content was overwritten: {content}"
            )

        # Ensure file2 (e.g. notes.txt.txt) was not created at all
        assert file2 not in files, (
            f"Expected '{file2}' to not be created, but it was found."
        )
