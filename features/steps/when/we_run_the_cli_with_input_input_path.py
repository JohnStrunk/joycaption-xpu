from behave import when
from features.support.cli_runner import run_joycaption_cli


@when('we run the CLI with input "{input_path}"')
def step_impl(context, input_path):
    args = ["--input", input_path]
    context.exit_code, context.stdout, context.stderr = run_joycaption_cli(args)
