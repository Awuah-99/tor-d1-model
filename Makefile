# Makefile for TOR-D1 Research Project

# Directories
PROPOSAL_DIR = proposal
PAPER_DIR = paper

# Final PDF Targets
PROPOSAL_PDF = $(PROPOSAL_DIR)/main.pdf
PAPER_PDF = $(PAPER_DIR)/main.pdf

# Default target
all: proposal paper

# Build Proposal
proposal: $(PROPOSAL_PDF)

$(PROPOSAL_PDF): $(wildcard $(PROPOSAL_DIR)/*.tex $(PROPOSAL_DIR)/*.bib)
	@echo "Building Proposal..."
	cd $(PROPOSAL_DIR) && latexmk -pdf -interaction=nonstopmode main.tex
	@echo "Proposal built: $(PROPOSAL_PDF)"

# Build Paper
paper: $(PAPER_PDF)

$(PAPER_PDF): $(wildcard $(PAPER_DIR)/*.tex $(PAPER_DIR)/*.bib)
	@echo "Building Paper..."
	cd $(PAPER_DIR) && latexmk -pdf -interaction=nonstopmode main.tex
	@echo "Paper built: $(PAPER_PDF)"

# Clean up auxiliary files
clean:
	cd $(PROPOSAL_DIR) && latexmk -C
	cd $(PAPER_DIR) && latexmk -C

.PHONY: all proposal paper clean
