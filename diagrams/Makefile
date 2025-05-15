# How to use:
# With terminal location in same folder as this file write and execute the following commands
# to create or clean the generated images (png, svg):
# - make
# - make clean

# diagrams/Makefile

# Recursively find .dot files from the current directory
DOT_FILES := $(shell find . -name '*.dot')

# Output formats
FORMATS := png svg

# Rule: Convert each .dot into .png and .svg
all: $(foreach f,$(DOT_FILES),$(foreach ext,$(FORMATS),$(f:%.dot=%.${ext})))

# Pattern rule for generating each image
%.png: %.dot
	@echo "Generating $@"
	dot -Tpng $< -o $@

%.svg: %.dot
	@echo "Generating $@"
	dot -Tsvg $< -o $@

# Remove all generated .png and .svg files
clean:
	@echo "Cleaning generated images..."
	find . -type f \( -name '*.png' -o -name '*.svg' \) -delete
