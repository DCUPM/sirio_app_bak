# diagrams/Makefile

# How to use:
# - make                         → generate all .png and .svg from all .dot files
# - make file=path/to/file.dot   → generate outputs for a specific .dot file
# - make clean                   → delete all generated .png and .svg files

DOT_FILES := $(shell find . -name '*.dot' -not -path './images/*')
FORMATS := png svg

# Default target
.PHONY: all
all:
ifeq ($(file),)
	$(MAKE) generate_all
else
	$(MAKE) single file=$(file)
endif

.PHONY: generate_all
generate_all:
	@for f in $(DOT_FILES); do \
		dir=$$(dirname $$f); \
		base=$$(basename $$f .dot); \
		imgdir=$$dir/images; \
		mkdir -p $$imgdir; \
		for ext in $(FORMATS); do \
			out=$$imgdir/$$base.$$ext; \
			if [ ! -f $$out ]; then \
				echo "Generating $$out"; \
				dot -T$$ext $$f -o $$out; \
			else \
				echo "$$out already exists, skipping."; \
			fi; \
		done; \
	done

.PHONY: single
single:
	@if [ -z "$(file)" ]; then \
		echo "❌ Error: Please provide a .dot file like: make file=flows/example.dot"; \
		exit 1; \
	elif [ ! -f "$(file)" ]; then \
		echo "❌ Error: File '$(file)' not found."; \
		exit 1; \
	else \
		dir=$$(dirname "$(file)"); \
		base=$$(basename "$(file)" .dot); \
		imgdir=$$dir/images; \
		mkdir -p $$imgdir; \
		for ext in $(FORMATS); do \
			out=$$imgdir/$$base.$$ext; \
			if [ ! -f $$out ]; then \
				echo "Generating $$out"; \
				dot -T$$ext "$(file)" -o $$out; \
			else \
				echo "$$out already exists, skipping."; \
			fi; \
		done; \
	fi

.PHONY: clean
clean:
	@echo "🧹 Cleaning generated images..."
	find . -type f \( -path './*/images/*.png' -o -path './*/images/*.svg' \) -delete
