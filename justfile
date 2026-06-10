test:
	uv run ruff check --fix .
	uv run mypy src
	uv run pytest tests
publish: test
    uv build
    uv publish
