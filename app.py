"""APP-010 Template Studio — entry point."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.abspath(__file__))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

import streamlit as st
from engine import init_state

st.set_page_config(page_title="Template Studio — OSEPA PMU Tools",
                   page_icon="🗂", layout="wide")
init_state()

st.markdown("# 🗂 Template Studio")
st.markdown("**APP-010 · OSEPA PMU Tool Suite**")
st.markdown("---")
st.markdown("""
### What this tool does

Manage all reusable templates for the PMU Tool Suite in one place.

Browse the shared template library, generate blank starter templates for common
PMU workflows, register your own templates, and export template packages for
distribution to field teams.

---

### Workflow

| Step | Page | What you do |
|------|------|-------------|
| 1 | **Library** | Browse all registered templates, search, filter, download |
| 2 | **Register** | Upload a file and register it in the shared library |
| 3 | **Create** | Generate blank starter templates (ATR, MOM, Report, Survey, Dashboard) |
| 4 | **Export** | Select templates and download as ZIP package + catalog |

---

### Built-in Templates

| Template | Format | Purpose |
|----------|--------|---------|
| ATR Register | Excel | Track meeting action points with status dropdown |
| Meeting Minutes (MOM) | Word | Standard MOM with attendees, agenda, action points |
| Quarterly Progress Report | Word | Programme report template with all standard sections |
| Survey Data Form | Excel | Structured data collection with metadata and dictionary |
| KPI Dashboard | Excel | Pre-formatted dashboard with KPI card areas |
| KPI Scorecard | Excel | District-wise scorecard with traffic-light ratings |
""")
st.info("👈 Use the sidebar to navigate between pages.")
