PYTHON ?= python
export PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1
export OMP_NUM_THREADS=1
.PHONY: demo test verify audit
demo:
	$(PYTHON) -B demo.py
test:
	$(PYTHON) -B adapter/synthetic_test.py
	$(PYTHON) -B -m unittest discover -s tests -v
verify: audit demo test
audit:
	$(PYTHON) -B validate/release.py
