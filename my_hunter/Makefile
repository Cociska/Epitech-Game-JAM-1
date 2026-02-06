PYTHON	= python3

all: run

venv:
	$(PYTHON) -m venv .venv
	. .venv/bin/activate && pip install -r requirements.txt

run:
	$(PYTHON) main.py

clean:
	rm -rf .venv __pycache__

.PHONY: all venv run clean
