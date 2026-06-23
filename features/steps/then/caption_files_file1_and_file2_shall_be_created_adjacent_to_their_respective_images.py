from behave import then
import os


@then(
    'caption files "{file1}" and "{file2}" shall be created adjacent to their respective images'
)
def step_impl(context, file1, file2):
    found1 = False
    found2 = False
    for root, dirs, files in os.walk("."):
        if file1 in files:
            found1 = True
        if file2 in files:
            found2 = True
    assert found1, f"Expected '{file1}' to be created, but it was not."
    assert found2, f"Expected '{file2}' to be created, but it was not."
