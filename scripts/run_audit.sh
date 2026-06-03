#!/usr/bin/env bash
set -euo pipefail

python -m pytest tests/test_mathematical_correctness.py
