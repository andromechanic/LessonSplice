"""Command line entry point."""

import argparse
import importlib.metadata
import sys
from tempfile import TemporaryDirectory


def doctor():
    try:
        from .render import check_installation

        with TemporaryDirectory() as directory:
            check_installation(directory)
    except Exception as error:
        print(f"doctor: {error}. Install with python -m pip install -e .", file=sys.stderr)
        return 1
    print(f"Python {sys.version.split()[0]} | Manim {importlib.metadata.version('manim')} | Typst, fonts and H.264 OK")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(prog="chalkcast")
    parser.add_subparsers(dest="command", required=True).add_parser("doctor")
    parser.parse_args(argv)
    return doctor()
