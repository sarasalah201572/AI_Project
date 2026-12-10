PYTHON ?= python3

.PHONY: install run all test

install:
	./install.sh

run:
	./run.sh

all: install run

test:
	$(PYTHON) -m pytest -q
