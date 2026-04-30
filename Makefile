# Makefile

TEX_DIR = latex
HTML_DIR = html

TEX_FILES = grindelwald.tex lema.tex
HTML_FILES = $(addprefix $(HTML_DIR)/, $(TEX_FILES:.tex=.html))

PYTHON = python
SCRIPT = latex2html.py

all: $(HTML_FILES)

$(HTML_DIR)/%.html: $(TEX_DIR)/%.tex
	mkdir -p $(HTML_DIR)
	$(PYTHON) $(SCRIPT) $< $@

clean:
	rm -f $(HTML_DIR)/*.html