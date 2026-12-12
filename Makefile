# Makefile for TOR-D1 Research Project

# Directories
PROPOSAL_DIR = proposal
PAPER_DIR = paper
LATEXMK = latexmk
LATEXMKFLAGS = -pdf -cd -interaction=nonstopmode -halt-on-error -file-line-error 

# Final PDF Targets
PROPOSAL_PDF = $(PROPOSAL_DIR)/main.pdf
PAPER_PDF = $(PAPER_DIR)/main.pdf
DOCS = proposal paper

# Default target
all: proposal paper
.DEFAULT_GOAL := all

# Build Proposal
proposal: $(PROPOSAL_PDF)
all: $(DOCS)

$(PROPOSAL_PDF): $(wildcard $(PROPOSAL_DIR)/*.tex $(PROPOSAL_DIR)/*.bib)
	@echo "Building Proposal..."
	cd $(PROPOSAL_DIR) && latexmk -pdf -interaction=nonstopmode main.tex
	@echo "Proposal built: $(PROPOSAL_PDF)"

# Build one document: make proposal / make paper
$(DOCS):
	$(LATEXMK) $(LATEXMKFLAGS) $@/main.tex


# Build Paper
paper: $(PAPER_PDF)

# Remove auxiliary files, keep the PDFs
+clean:
	$(LATEXMK) -c -cd $(DOCS:%=%/main.tex)

$(PAPER_PDF): $(wildcard $(PAPER_DIR)/*.tex $(PAPER_DIR)/*.bib)
	@echo "Building Paper..."
	cd $(PAPER_DIR) && latexmk -pdf -interaction=nonstopmode main.tex
	@echo "Paper built: $(PAPER_PDF)"

# Remove auxiliary files and PDFs
+distclean:
	$(LATEXMK) -C -cd $(DOCS:%=%/main.tex)

# Clean up auxiliary files
clean:
	cd $(PROPOSAL_DIR) && latexmk -C
	cd $(PAPER_DIR) && latexmk -C

help:
	@echo "make [all|proposal|paper|clean|distclean]"

.PHONY: all proposal paper clean
.PHONY: all $(DOCS) clean distclean help
