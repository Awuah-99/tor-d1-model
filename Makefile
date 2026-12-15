# Makefile for the TOR-D1 research project
#
# make 				build the proposal and the paper
# make proposal     build proposal/main.pdf
# make paper   		build paper/main.pdf
# make data         regenerate the processed assay tables (parquet)
# make clean  		remove LaTex auxiliary files, keep the PDFs
# make distclean 	remove auxiliary files and the PDFs


DOCS 			= proposal paper
LATEXMK 		= latexmk
LATEXMKFLAGS 	= -pdf -cd -interaction=nonstopmode -halt-on-error -file-line-error
PYTHON 			= .venv/bin/python

.DEFAULT_GOAL := all
.PHONY: all $(DOCS) data clean distclean help

all: $(DOCS)

$(DOCS):
	$(LATEXMK) $(LATEXMKFLAGS) $@/main.tex

data:
	$(PYTHON) data/processed/bonnyLight_assay.py

clean:
	$(LATEXMK) -c -cd $(DOCS:%=%/main.tex)

distclean:
	$(LATEXMK) -C -cd $(DOCS:%=%/main.tex)



help:
	@echo "make [all|proposal|paper|clean|distclean]"


