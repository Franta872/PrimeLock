#!/bin/bash

zip -r primelock.zip . -x \
    ".git/*" \
    "venv/*" \
    ".venv/*" \
    ".env" \
    "*.pyc" \
    "*/__pycache__/*" \
    "__pycache__/*" \
    "*.zip" \
    "*.vault" \
    "LICENSE"

