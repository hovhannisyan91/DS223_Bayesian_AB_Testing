.PHONY: up preview setup build test clean

up: setup
	uv run quarto preview --render all --port 4200 --no-browser

preview: up

setup:
	uv sync --locked

build: setup
	uv run quarto render

test: build
	uv run --directory .. pytest tests/test_tutorial_examples.py tests/test_tutorial_routes.py -q

clean:
	rm -rf docs .quarto
