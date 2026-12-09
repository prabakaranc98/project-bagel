# make              build figures and build/<deck>.pdf   (DECK defaults to master.md)
# make DECK=x.md    build another deck in this folder
# make watch        live preview
export CHROME_PATH ?= /Applications/Google Chrome.app/Contents/MacOS/Google Chrome
DECK ?= master.md
MARP := npx marp --no-stdin --config marp.config.cjs
TEX  := $(wildcard figures/tikz/*.tex)
FIGS := $(patsubst figures/tikz/%.tex,figures/svg/%.svg,$(TEX))
PDF  := build/$(basename $(DECK)).pdf

all: figures $(PDF)
figures: $(FIGS)

figures/svg/%.svg: figures/tikz/%.tex figures/style.tex
	@mkdir -p build figures/svg
	cd figures/tikz && TEXINPUTS=..: xelatex -interaction=nonstopmode -halt-on-error -output-directory=../../build $*.tex >/dev/null || (grep -m3 '^!' ../../build/$*.log; exit 1)
	pdftocairo -svg build/$*.pdf $@

$(PDF): $(DECK) theme/learning-hour.css $(FIGS) $(wildcard figures/svg-src/*.svg)
	$(MARP) $(DECK) -o $@

notes:
	$(MARP) $(DECK) --notes -o build/$(basename $(DECK))-notes.txt

html:
	$(MARP) $(DECK) -o build/$(basename $(DECK)).html

watch:
	$(MARP) -w -p $(DECK)

clean:
	rm -rf build/* figures/svg/*
.PHONY: all figures notes html watch clean
