.PHONY: install clean lint


install:
	uv sync


debug:
	


clean:
	rm -rf __pycache__
	rm -rf llm_sdk/__pycache__
	rm -rf .mypy_cache


lint:
	flake8 main.py ModelConstrainer.py llm_sdk/*
	mypy main.py ModelConstrainer.py llm_sdk/Small_LLM_Model.py --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs

lint-strict:
	flake8 main.py ModelConstrainer.py llm_sdk/*
	mypy main.py ModelConstrainer.py llm_sdk/Small_LLM_Model.py --warn-return-any --warn-unused-ignores --ignore-missing-imports --disallow-untyped-defs --check-untyped-defs --strict