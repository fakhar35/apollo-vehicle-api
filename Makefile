# Build/run/test commands for the Vehicle API.
# Works with GNU make on Linux/macOS. On Windows, run it from Git Bash.

ifeq ($(OS),Windows_NT)
    PYTHON ?= py -3
    VENV_BIN := .venv/Scripts
else
    PYTHON ?= python3
    VENV_BIN := .venv/bin
endif

VENV_PY := $(VENV_BIN)/python

.PHONY: install run test clean

## install: create the virtual environment and install pinned dependencies
install:
	$(PYTHON) -m venv .venv
	$(VENV_PY) -m pip install --upgrade pip
	$(VENV_PY) -m pip install -r requirements.txt

## run: start the API with auto-reload at http://localhost:8000 (docs at /docs)
run:
	$(VENV_PY) -m uvicorn vehicle_api.server:app --reload

## test: run the full test suite
test:
	$(VENV_PY) -m pytest

## clean: remove the virtual environment, caches and the local SQLite database
clean:
	rm -rf .venv .pytest_cache vehicles.db
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
