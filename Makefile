GENERATORS := $(wildcard generators/*.py)
GENERATORS := $(filter-out generators/__init__.py generators/utils.py, $(GENERATORS))

.PHONY: all clean

all:
	@mkdir -p output
	@for gen in $(GENERATORS); do \
		echo "Running $$gen..."; \
		cd generators && python3 $$(basename $$gen) && cd ..; \
	done
	@echo "Done. G-code files in output/"

clean:
	rm -f output/*.gcode
