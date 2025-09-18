import altair as alt
import pandas as pd

sweeps = pd.read_parquet("./output/gapfree_sweeps.parquet")
print(sweeps.columns)

# Extract variables from filename
parts = sweeps["filename"].str.split("_")
sweeps["date"] = parts.str[0]

print(sweeps["date"].unique())

charts = []
for filename in sweeps["filename"].unique():
    chart = (
        alt.Chart(sweeps[sweeps["filename"] == filename])
        .mark_line()
        .encode(
            x=alt.X("Time (seconds)"),
            y="Membrane Potential (mV)",
        )
        .interactive(bind_y=False)
        .properties(width=1800, title=filename)
    )
    charts.append(chart)

alt.vconcat(*charts).save("./output/gapfree.html")
