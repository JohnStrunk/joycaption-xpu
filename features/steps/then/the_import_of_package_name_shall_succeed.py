from behave import then


@then('the import of "{package_name}" shall succeed')
def step_impl(context, package_name):
    assert context.import_success, f"Import of package '{package_name}' failed."
