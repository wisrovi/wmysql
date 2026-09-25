#!/usr/bin/env bash
set -e

echo "=== Calculating Code Coverage for WMySQL ==="
PYTHONPATH=src pytest --cov=wmysql --cov-report=term-missing --cov-report=html test/unit/
echo "=== Coverage Report Generated in htmlcov/index.html ==="
