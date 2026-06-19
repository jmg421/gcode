GENERATORS := $(wildcard generators/*.py)
GENERATORS := $(filter-out generators/__init__.py generators/utils.py, $(GENERATORS))

SESSIONS := $(wildcard sessions/*.py)

.PHONY: all generators sessions clean

all: generators sessions

generators:
	@mkdir -p output
	@for gen in $(GENERATORS); do \
		echo "  generating $$gen..."; \
		python3 $$gen; \
	done
	@echo "Generator output written to output/"

sessions:
	@mkdir -p output
	@for s in $(SESSIONS); do \
		echo "  building session $$s..."; \
		python3 $$s; \
	done
	@echo "Session output written to output/"

clean:
	rm -f output/*.gcode
