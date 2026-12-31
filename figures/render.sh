#!/usr/bin/env bash
# Keep generated, data-bearing assets inside a private working copy.
set -euo pipefail
cd "$(dirname "$0")"
export MPLBACKEND=Agg
export OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 OMP_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
case "${1:---framework}" in
    --framework)
        python -B src/framework.py
        printf 'Figure 1 is ready in figures/output. No research inputs were read.\n'
        exit 0
        ;;
    --data)
        for f in ../input/{countries,paired,paths,weights}.csv ../src/policies.json; do
            if [[ ! -s "$f" ]]; then
                echo "Missing $f. See figures/README.md for the private study build." >&2
                exit 1
            fi
        done
        ;;
    *)
        echo "Usage: bash figures/render.sh [--framework|--data]" >&2
        exit 2
        ;;
esac
mkdir -p charts output
python -B src/check_inputs.py --write
python -B src/plots.py
python -B art/geo/rebuild.py --out art
python -B art/make_surfaces.py
python -B src/formula.py
python -B src/compose.py
for i in 1 2 3 4 5; do
    inkscape "output/Gallery-$i.svg" --export-filename="output/Gallery-$i.pdf"
done
python -B src/print.py
for i in 1 2 3 4 5; do
    inkscape "output/Print-$i.svg" --export-filename="output/Print-$i.pdf"
done
python -B src/framework.py --preserve-comparison
pdfunite output/Gallery-{1,2,3,4,5}.pdf EthosGPT-Figures.pdf
printf 'Built five print figures, five galleries, a comparison, a combined PDF and a draw.io file. Keep outputs private.\n'
