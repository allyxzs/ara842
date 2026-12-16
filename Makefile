.PHONY: build test demo grafico serve assets check clean

build:
	python3 -m compileall -q src bin/ara842
	./bin/ara842 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara842 demo

grafico:
	./bin/ara842 grafico assets/grafico.svg

serve:
	./bin/ara842 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara842 demo
	./bin/ara842 planejar exemplo/live.json
	./bin/ara842 grafico /tmp/grafico-842.svg
	diff assets/grafico.svg /tmp/grafico-842.svg

clean:
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
