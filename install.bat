@echo off
python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip setuptools
pip install -e ./api
pip install -e ./platform
python -m unittest discover -s tests -p "test_*.py" -v