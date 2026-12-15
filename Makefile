.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara539 demo

grafico:
	./bin/ara539 grafico assets/grafico.svg

serve:
	./bin/ara539 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara539 grafico /tmp/grafico-539.svg
	diff assets/grafico.svg /tmp/grafico-539.svg

clean:
	rm -rf src/analista/__pycache__ tests/__pycache__
