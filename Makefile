# Makefile

TEX_DIR = latex
HTML_DIR = docs

TEX_FILES = Lenk.tex Grindelwald.tex Lema.tex
HTML_FILES = $(addprefix $(HTML_DIR)/, $(TEX_FILES:.tex=.html))

PYTHON = python
SCRIPT = latex2html.py

all: $(HTML_FILES)

$(HTML_DIR)/%.html: $(TEX_DIR)/%.tex
	mkdir -p $(HTML_DIR)
	$(PYTHON) $(SCRIPT) $< $@

clean:
	find $(HTML_DIR) -maxdepth 1 -name "*.html" ! -name "index.html" -delete