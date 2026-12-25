"""One colour for one meaning, on every page.

  * Brand teal for the headline series; slate greys for context
  * A Thai region keeps its colour everywhere (Bangkok, Central, North, Northeast, South)
  * Ordered things (age bands, fiscal years) use one ramp, light to dark
"""
BRAND, BRAND_DARK = "#0e7c86", "#0a5f67"
INK, MUTED, GRID = "#171717", "#666666", "#eef0f3"
FADED = "#c7ccd4"
ACCENT = "#d97706"          # the one thing a chart is pointing at, when it is not the brand series

REGION_COLORS = {"Whole Kingdom": "#1f2328", "Bangkok": "#2563eb", "Central (excl. Bangkok)": "#0e7c86",
                 "North": "#7c3aed", "Northeast": "#d97706", "South": "#db2777"}
AGE_COLORS = {"60-69": "#9fd3d8", "70-79": "#3fa3ad", "80+": "#0a5f67"}
YEAR_RAMP = ["#bfe3e6", "#5fb3bb", "#0a5f67"]
TEAL = ["#e7f4f5", "#bfe3e6", "#7fc5cc", "#3fa3ad", "#0e7c86", "#0a5f67"]


def region_color(name, default=FADED):
    return REGION_COLORS.get(str(name), default)
