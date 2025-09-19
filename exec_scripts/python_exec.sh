#!/bin/bash

# Set Python optimization flags
export PYTHONOPTIMIZE=2
export PYTHONDONTWRITEBYTECODE=1

# Execute Python code with optimizations
python3 -O /code/temp/code.py > /code/temp/output.txt 2>&1
exit $? 