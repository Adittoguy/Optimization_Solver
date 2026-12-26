"""Reusable compact UI components."""

from .number_formatter import format_value
from .reporting import LABELS


# // Function Name : display_frame
# // Description   : Format a copy of tabular data.
# // Input         : See signature
# // Output        : See docstring
# // Author        : Aditya Bhaskar Sanap
# // Date          : 02/12/2026
def display_frame(frame, digits=6):
    """Return a display-only dataframe with compact cells."""
    return frame.apply(lambda col: col.map(lambda v: format_value(v, digits)))


# // Function Name : record_table
# // Description   : Present recorded fields as readable parameter rows.
# // Input         : See signature
# // Output        : See docstring
# // Author        : Aditya Bhaskar Sanap
# // Date          : 02/12/2026
def record_table(st, row, digits=6):
    """Render a parameter table without raw JSON."""
    st.table(
        [
            {
                "Parameter": LABELS.get(k, k.replace("_", " ").capitalize()),
                "Value": format_value(v, digits),
            }
            for k, v in row.items()
        ]
    )


# // Function Name : compact_figure
# // Description   : Use concise numeric ticks and hover labels.
# // Input         : See signature
# // Output        : See docstring
# // Author        : Aditya Bhaskar Sanap
# // Date          : 02/12/2026
def compact_figure(fig, digits=6):
    """Apply Plotly general numeric formatting without altering trace data."""
    fmt = f".{max(1,digits)}g"
    fig.update_xaxes(tickformat=fmt, hoverformat=fmt)
    fig.update_yaxes(tickformat=fmt, hoverformat=fmt)
    fig.update_scenes(xaxis_tickformat=fmt, yaxis_tickformat=fmt, zaxis_tickformat=fmt)
    for trace in fig.data:
        if trace.type in ("scatter", "scatter3d", "contour", "surface"):
            template = "x: %{x:" + fmt + "}<br>y: %{y:" + fmt + "}"
            if trace.type in ("scatter3d", "contour", "surface"):
                template += "<br>z: %{z:" + fmt + "}"
            trace.hovertemplate = template + "<extra>%{fullData.name}</extra>"
            if trace.type in ("contour", "surface"):
                trace.colorbar.tickformat = fmt
    return fig
