from behave import when
from features.support.cli_runner import run_joycaption_cli


@when(
    'we run the CLI using prompt "{prompt}" and prompt file "{prompt_file}" with input "{input_path}"'
)
def step_impl(context, prompt, prompt_file, input_path):
    args = ["--input", input_path, "--prompt", prompt, "--prompt-file", prompt_file]
    context.exit_code, context.stdout, context.stderr = run_joycaption_cli(args)
