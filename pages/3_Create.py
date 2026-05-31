"""Page 3 — Generate built-in blank templates."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

from pathlib import Path
import streamlit as st
from engine import (
    init_state, reset_state,
    BUILT_IN_TEMPLATES, TYPE_ICONS, MIME_TYPES,
    create_template, CREATORS,
    store_generated, get_generated,
)
from shared import register_template, list_templates

_BUILTIN_DIR = Path(_PMU_ROOT) / "templates" / "built-in"
_BUILTIN_DIR.mkdir(parents=True, exist_ok=True)

st.set_page_config(page_title="Create — Template Studio", page_icon="✨", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 🗂 Template Studio")
    st.caption("APP-010 · OSEPA PMU Tool Suite")
    st.markdown("---")
    st.info(f"**{len(list_templates())}** template(s) in library")
    if st.button("🗑 Reset Studio State", use_container_width=True): reset_state(); st.rerun()

st.markdown("# ✨ Create Built-in Templates")
st.caption("Generate blank starter templates for common PMU workflows — ready to use immediately")
st.markdown("---")

st.info("Each template is generated fresh with placeholder text and structure. "
        "Click **Generate** to create the file, then download or register it in the library.")

DESCRIPTIONS = {
    "atr": (
        "**ATR Register (Excel)**\n\n"
        "Tracks meeting action points with: ATR ID, Action Point, Responsible Party, "
        "Due Date, Status (dropdown), Evidence. Includes status legend and 3 sample rows."
    ),
    "mom": (
        "**Meeting Minutes / MOM (Word)**\n\n"
        "Full MOM template: meeting details, attendees table, agenda, discussion & decisions, "
        "action points table, next meeting, signature block."
    ),
    "report": (
        "**Quarterly Progress Report (Word)**\n\n"
        "Programme report template with: cover page, executive summary, KPIs, "
        "programme activities, financial progress, challenges, way forward, annexures."
    ),
    "survey": (
        "**Survey Data Form (Excel)**\n\n"
        "Structured data collection workbook with Survey Metadata sheet, "
        "Response Data sheet (with freeze pane + auto-filter), and Data Dictionary."
    ),
    "dashboard": (
        "**KPI Dashboard (Excel)**\n\n"
        "Pre-formatted dashboard with 4 KPI card areas, chart placeholder zones, "
        "and a separate Data Entry sheet with sample column headers."
    ),
    "scorecard": (
        "**KPI Scorecard (Excel)**\n\n"
        "District/block-wise scorecard with traffic-light rating columns (Green/Yellow/Red dropdown), "
        "composite score column, and legend sheet."
    ),
}

# ── Template cards in 2-column grid ──────────────────────────────────────────
keys = list(BUILT_IN_TEMPLATES.keys())
for i in range(0, len(keys), 2):
    pair = keys[i:i+2]
    cols = st.columns(2)
    for j, key in enumerate(pair):
        meta = BUILT_IN_TEMPLATES[key]
        tp   = meta["type"]
        icon = TYPE_ICONS.get(tp, "📄")
        with cols[j]:
            with st.container(border=True):
                st.markdown(DESCRIPTIONS[key])
                st.caption(f"Format: **{tp.upper()}**  ·  Tags: {', '.join(meta['tags'])}")

                gen = get_generated(key)
                if gen:
                    fname, content = gen
                    mime = MIME_TYPES.get(tp, "application/octet-stream")
                    c1, c2 = st.columns(2)
                    with c1:
                        st.download_button(f"⬇ Download {fname}", data=content,
                                           file_name=fname, mime=mime,
                                           use_container_width=True,
                                           key=f"dl_{key}")
                    with c2:
                        if st.button("📚 Register in Library", key=f"reg_{key}",
                                     use_container_width=True):
                            dest = _BUILTIN_DIR / fname
                            dest.write_bytes(content)
                            register_template(
                                name=meta["name"],
                                path=str(dest),
                                app_id="APP-010",
                                description=meta["description"],
                                template_type=tp,
                                tags=meta["tags"],
                            )
                            st.success(f"Registered **{meta['name']}** in library.")

                if st.button(f"{icon} Generate — {meta['name']}", key=f"gen_{key}",
                             use_container_width=True, type="primary"):
                    with st.spinner("Generating template…"):
                        fname, buf = create_template(key)
                        store_generated(key, fname, buf.read())
                    st.success(f"Generated **{fname}**.")
                    st.rerun()
