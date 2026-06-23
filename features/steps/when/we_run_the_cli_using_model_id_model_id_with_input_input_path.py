from behave import when
from features.support.cli_runner import run_joycaption_cli


@when('we run the CLI using model ID "{model_id}" with input "{input_path}"')
def step_impl(context, model_id, input_path):
    args = ["--input", input_path, "--model-id", model_id]
    context.exit_code, context.stdout, context.stderr = run_joycaption_cli(args)
