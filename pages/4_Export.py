"""Page 4 — Export selected templates as a ZIP package + catalog."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

from pathlib import Path
import streamlit as st
import pandas as pd
from engine import (
    init_state, reset_state, TYPE_ICONS,
    set_export_selection, get_export_selection,
    generate_catalog, create_zip_package,
)
from shared import list_templates

st.set_page_config(page_title="Export — Template Studio", page_icon="📦", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 🗂 Template Studio")
    st.caption("APP-010 · OSEPA PMU Tool Suite")
    st.markdown("---")
    all_t = list_templates()
    st.info(f"**{len(all_t)}** template(s) available")
    if st.button("🗑 Reset Studio State", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 📦 Export Templates")
st.caption("Download a catalog of all templates or package selected templates as a ZIP")
st.markdown("---")

all_templates = list_templates()

# ── Template catalog ───────────────────────────────────────────────────────────
st.markdown("### Template Catalog")
st.caption("A formatted Excel catalog of all registered templates")

if all_templates:
    if st.button("📊 Generate catalog.xlsx", use_container_width=False, type="primary"):
        with st.spinner("Generating catalog…"):
            cat_buf = generate_catalog(all_templates)
        st.download_button("⬇ Download catalog.xlsx", data=cat_buf,
                           file_name="PMU_Template_Catalog.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                           use_container_width=False)

    # Preview table
    rows = []
    for t in all_templates:
        p = Path(t.get("path",""))
        rows.append({
            "Name": t.get("name",""),
            "Type": f"{TYPE_ICONS.get(t.get('type',''),'📄')} {t.get('type','')}",
            "App": t.get("app_id",""),
            "Tags": ", ".join(t.get("tags",[])),
            "Registered": t.get("registered",""),
            "File": "✅" if p.exists() else "⚠️ Missing",
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)
else:
    st.info("No templates registered yet. Use **Create** to generate built-in templates.")

st.markdown("---")

# ── ZIP package export ────────────────────────────────────────────────────────
st.markdown("### Package Selected Templates")
st.caption("Download selected templates as a ZIP file with metadata and README")

if not all_templates:
    st.stop()

present = [t for t in all_templates if Path(t.get("path","")).exists()]
missing = [t for t in all_templates if not Path(t.get("path","")).exists()]

if missing:
    st.warning(f"{len(missing)} template(s) have missing files and cannot be packaged.")

if not present:
    st.info("No accessible template files available for packaging.")
    st.stop()

st.markdown("**Select templates to include:**")
select_all = st.checkbox("Select all available templates", value=False)

selected_ids = []
cols = st.columns(2)
for i, t in enumerate(present):
    with cols[i % 2]:
        checked = select_all or (t.get("id","") in get_export_selection())
        if st.checkbox(
            f"{TYPE_ICONS.get(t.get('type',''),'📄')} {t.get('name','')} "
            f"({t.get('type','')})",
            value=checked,
            key=f"sel_{t.get('id','')}",
        ):
            selected_ids.append(t.get("id",""))

set_export_selection(selected_ids)

selected_templates = [t for t in present if t.get("id","") in selected_ids]
st.caption(f"**{len(selected_templates)}** template(s) selected")

if selected_templates:
    if st.button(f"📦 Package {len(selected_templates)} Template(s) as ZIP",
                 type="primary", use_container_width=True):
        with st.spinner("Creating ZIP package…"):
            zip_fname, zip_buf = create_zip_package(selected_templates)
        st.success(f"Package ready — {len(selected_templates)} template(s) included.")
        st.download_button(f"⬇ Download {zip_fname}", data=zip_buf,
                           file_name=zip_fname, mime="application/zip",
                           use_container_width=True, type="primary")
