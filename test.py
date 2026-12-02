#!/usr/bin/env python3
"""Compatibility entry point. Use simulate.py for the desktop simulator."""
import sys

from simulate import main

if __name__ == "__main__":
    raise SystemExit(main(["--headless", *sys.argv[1:]]))
