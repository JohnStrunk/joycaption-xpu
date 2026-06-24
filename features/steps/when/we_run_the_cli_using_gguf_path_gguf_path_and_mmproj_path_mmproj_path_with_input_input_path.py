from behave import when
from features.support.cli_runner import run_joycaption_cli


@when(
    'we run the CLI using GGUF path "{gguf_path}" and MMProj path "{mmproj_path}" with input "{input_path}"'
)
def step_impl(context, gguf_path, mmproj_path, input_path):
    args = [
        "--input",
        input_path,
        "--gguf-path",
        gguf_path,
        "--mmproj-path",
        mmproj_path,
    ]
    context.exit_code, context.stdout, context.stderr = run_joycaption_cli(args)
