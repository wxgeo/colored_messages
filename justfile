test:
	uv run ruff check --fix .
	uv run mypy .
	uv run pytest tests
