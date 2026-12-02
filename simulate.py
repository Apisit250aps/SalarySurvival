#!/usr/bin/env python3
"""Open the Salary Survival simulator, or use --headless for a terminal run."""
import os
from pathlib import Path
from secrets import randbelow
import sys


def main(argv=None):
    arguments = list(sys.argv[1:] if argv is None else argv)
    project = Path(__file__).resolve().parent
    environment = project / ".venv"
    python_path = ("Scripts", "python.exe") if os.name == "nt" else ("bin", "python")
    interpreter = environment.joinpath(*python_path)
    if interpreter.is_file() and Path(sys.prefix).resolve() != environment.resolve():
        os.execv(interpreter, [str(interpreter), str(Path(__file__).resolve()), *arguments])

    sys.path.insert(0, str(project / "game" / "core"))
    from scripts.simulate import parse_args, run_console

    window_flags = {"--headless", "--plots", "--no-plots"}
    explicit_seed = any(argument == "--seed" or argument.startswith("--seed=") for argument in arguments)
    if all(argument in window_flags for argument in arguments):
        arguments += ["--strategy", "learned", "--train", "--runs", "100", "--seed", str(randbelow(2**31))]
    parser, args = parse_args(arguments, desktop=True)
    if args.headless:
        run_console(parser, args)
        return 0

    try:
        import tkinter
    except ImportError as error:
        parser.exit(1, f"Desktop UI unavailable ({error}). Use --headless to run from the terminal.\n")
    try:
        root = tkinter.Tk()
    except tkinter.TclError as error:
        parser.exit(1, f"Desktop UI unavailable ({error}). Use --headless to run from the terminal.\n")
    from scripts.simulation_ui import launch

    return launch(root, args, seed_text=str(args.seed) if explicit_seed else "")


if __name__ == "__main__":
    raise SystemExit(main())
