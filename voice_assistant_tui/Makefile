.PHONY: install run test lint clean

install:
	uv pip install -e .

run:
	python -m assistant.app

test:
	pytest -q

lint:
	ruff check --fix .

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	rm -rf .pytest_cache
	rm -rf .ruff_cache