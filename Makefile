
ROOT_HTML := $(wildcard *.html)
ROOT_HTML_OUT := $(addprefix out/,$(ROOT_HTML))
ROOT_CSS := $(wildcard *.css)
ROOT_CSS_OUT := $(addprefix out/,$(ROOT_CSS))

JOURNAL := $(wildcard food-journal/*.xml)
JOURNAL_OUT := $(patsubst food-journal/%.xml,out/food-journal/%.html,$(JOURNAL))
ESSAYS := $(wildcard essays/*.html)
ESSAYS_OUT := $(patsubst essays/%.html,out/essays/%.html,$(ESSAYS))
MATH_ESSAYS := $(wildcard essays/math/*.xml)
MATH_ESSAYS_OUT := $(patsubst %.xml,out/%.html,$(MATH_ESSAYS))
MATH_EXPORTER := tools/math_exporter.py
UV ?= uv
IMAGES := $(wildcard images/*)
IMAGES_OUT := $(patsubst images/%,out/images/%,$(IMAGES))

MAE_1_SOURCE := adna/mae-1/main.c adna/mae-1/Makefile
ADNA_OUT := $(addprefix out/,$(MAE_1_SOURCE)) out/adna/mae-1.tar.gz

.PHONY: all
.DELETE_ON_ERROR:

all: $(ROOT_HTML_OUT) $(ROOT_CSS_OUT) $(JOURNAL_OUT) $(ESSAYS_OUT) $(MATH_ESSAYS_OUT) $(IMAGES_OUT) $(ADNA_OUT)

$(ROOT_HTML_OUT): out/%.html: %.html
	mkdir -p out
	cp $< $@
	
$(ROOT_CSS_OUT): out/%.css: %.css
	mkdir -p out
	cp $< $@

$(JOURNAL_OUT): out/food-journal/%.html: food-journal/%.xml
	mkdir -p out/food-journal
	food-journal/build $< > $@

$(ESSAYS_OUT): out/essays/%.html: essays/%.html
	mkdir -p out/essays
	cp $< $@
	
out/essays/math/%.html: essays/math/%.xml $(MATH_EXPORTER) | out/math_style.css
	mkdir -p "$(@D)"
	$(UV) run --script "$(MATH_EXPORTER)" "$<" > "$@"

$(IMAGES_OUT): out/images/%: images/%
	mkdir -p out/images
	cp $< $@

out/adna/%: adna/%
	mkdir -p "$(@D)"
	cp "$<" "$@"

out/adna/mae-1.tar.gz: $(MAE_1_SOURCE)
	mkdir -p "$(@D)"
	COPYFILE_DISABLE=1 tar -czf "$@" -C adna $(patsubst adna/%,%,$^)
