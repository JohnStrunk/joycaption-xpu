from behave import when
from features.support.dependency_checker import try_import_package


@when('we import the package "{package_name}"')
def step_impl(context, package_name):
    context.import_success = try_import_package(package_name)
