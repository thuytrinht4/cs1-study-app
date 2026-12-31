"""Card text -> Streamlit markdown.

The starter R cards hold their code in <pre> blocks. Streamlit collapses the line
breaks in raw <pre> HTML, which runs the code together (and everything after the first
# reads as one comment), so show those blocks as fenced R code instead.
"""
import html
import re

_PRE = re.compile(r"<pre>(.*?)</pre>", re.S)


def card_md(text: str | None) -> str:
    return _PRE.sub(lambda m: f"\n\n```r\n{html.unescape(m[1])}\n```\n\n", text or "")
