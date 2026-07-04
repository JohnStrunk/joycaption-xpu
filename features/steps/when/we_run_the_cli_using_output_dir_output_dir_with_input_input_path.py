from behave import when
from features.support.cli_runner import run_joycaption_cli


@when('we run the CLI using output dir "{output_dir}" with input "{input_path}"')
def step_impl(context, output_dir, input_path):
    args = ["--input", input_path, "--output-dir", output_dir]
    context.exit_code, context.stdout, context.stderr = run_joycaption_cli(args)
