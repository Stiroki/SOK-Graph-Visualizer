#!/usr/bin/env bash
set -e

python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip setuptools
pip install -e ./api
pip install -e ./platform
python -m unittest discover -s tests -p "test_*.py" -v