matlab -nodisplay -nosplash -nodesktop -r "run('./matlab-scripts/captrans_analysis.m'); exit;"
matlab -nodisplay -nosplash -nodesktop -r "run('./matlab-scripts/captrans_after_analysis.m'); exit;"

uv run iv-traces.py
matlab -nodisplay -nosplash -nodesktop -r "run('./matlab-scripts/iv_analysis.m'); exit;"

uv run analyse-grilling.py

uv run analyse-gapfree.py

uv run analyse-gapfree-no-plot.py
uv run plot-gapfree.py
