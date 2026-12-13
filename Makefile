PYTHON ?= python
INSTANCE ?= instances/mapa_10.json

.PHONY: run test experiments

run:
	$(PYTHON) main.py "$(INSTANCE)"

test:
	$(PYTHON) -m unittest discover -s tests -v

experiments:
	$(PYTHON) experiments.py
