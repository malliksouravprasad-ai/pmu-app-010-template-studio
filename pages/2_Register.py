"""Page 2 — Register a template in the shared library."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

from pathlib import Path
import shutil
import streamlit as st
from engine import init_state, reset_state, TEMPLATE_TYPES, TEMPLATE_CATEGORIES
from shared import register_template, list_templates

_TEMPLATES_DIR = Path(_PMU_ROOT) / "templates" / "user"
_TEMPLATES_DIR.mkdir(parents=True, exist_ok=True)

st.set_page_config(page_title="Register — Template Studio", page_icon="📥", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 🗂 Template Studio")
    st.caption("APP-010 · OSEPA PMU Tool Suite")
    st.markdown("---")
    st.info(f"**{len(list_templates())}** template(s) registered")
    if st.button("🗑 Reset Studio State", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 📥 Register Template")
st.caption("Upload any file and register it in the shared PMU template library")
st.markdown("---")

uploaded = st.file_uploader(
    "Upload template file (XLSX, DOCX, PPTX, CSV, JSON, or any format)",
    type=["xlsx","xls","docx","pptx","csv","json","pdf","txt"])

if uploaded:
    st.success(f"File ready: **{uploaded.name}** ({round(len(uploaded.getvalue())/1024,1)} KB)")

    with st.form("register_form"):
        c1, c2 = st.columns(2)
        with c1:
            name = st.text_input("Template Name *",
                                  value=Path(uploaded.name).stem.replace("_"," ").title(),
                                  placeholder="e.g., District ATR Register")
            template_type = st.selectbox("Template Type *",
                                          list(TEMPLATE_TYPES.keys()),
                                          format_func=lambda k: TEMPLATE_TYPES[k])
            app_id = st.text_input("Owner / App ID",
                                    value="SHARED",
                                    placeholder="e.g., SHARED, APP-008, APP-012")
        with c2:
            category = st.selectbox("Category",
                                     list(TEMPLATE_CATEGORIES.keys()),
                                     format_func=lambda k: TEMPLATE_CATEGORIES[k])
            description = st.text_area("Description", height=80,
                                        placeholder="Brief description of this template's purpose")
            tags_raw = st.text_input("Tags (comma-separated)",
                                      placeholder="e.g., district, atr, compliance, monthly")

        submitted = st.form_submit_button("Register Template", type="primary")
        if submitted:
            if not name.strip():
                st.error("Template name is required.")
            else:
                tags = [t.strip() for t in tags_raw.split(",") if t.strip()]
                # Save file to user templates dir
                dest = _TEMPLATES_DIR / uploaded.name
                dest.write_bytes(uploaded.getvalue())
                # Register in shared index
                entry = register_template(
                    name=name.strip(),
                    path=str(dest),
                    app_id=app_id.strip() or "SHARED",
                    description=description.strip(),
                    template_type=template_type,
                    tags=tags,
                )
                st.success(f"Template **{name.strip()}** registered successfully!")
                st.json(entry)

st.markdown("---")
st.markdown("### Recently Registered")
recent = sorted(list_templates(), key=lambda t: t.get("registered",""), reverse=True)[:5]
for t in recent:
    st.write(f"- **{t['name']}** ({t.get('type','')}) — {t.get('registered','')} — `{t.get('app_id','')}`")
