import sys
import io


def run_joycaption_cli(args):
    # Backup argv and std streams
    old_argv = sys.argv
    old_stdout = sys.stdout
    old_stderr = sys.stderr

    # Set up mock streams
    sys.stdout = io.StringIO()
    sys.stderr = io.StringIO()
    sys.argv = ["joycaption-cli"] + args

    exit_code = 0
    try:
        from joycaption.cli import main

        main()
    except SystemExit as e:
        exit_code = e.code if isinstance(e.code, int) else 0
    except Exception as e:
        sys.stderr.write(f"Exception raised: {str(e)}")
        exit_code = 1
    finally:
        stdout_val = sys.stdout.getvalue()
        stderr_val = sys.stderr.getvalue()
        # Restore argv and streams
        sys.argv = old_argv
        sys.stdout = old_stdout
        sys.stderr = old_stderr

    return exit_code, stdout_val, stderr_val
