"""Page 1 — Browse the template library."""
import sys, os
_APP_DIR  = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_PMU_ROOT = os.path.dirname(os.path.dirname(_APP_DIR))
for _p in [_PMU_ROOT, _APP_DIR]:
    if _p not in sys.path: sys.path.insert(0, _p)

from pathlib import Path
import streamlit as st
import pandas as pd
from engine import init_state, reset_state, TEMPLATE_TYPES, TYPE_ICONS, MIME_TYPES
from shared import list_templates, remove_template

st.set_page_config(page_title="Library — Template Studio", page_icon="📚", layout="wide")
init_state()

with st.sidebar:
    st.markdown("## 🗂 Template Studio")
    st.caption("APP-010 · OSEPA PMU Tool Suite")
    st.markdown("---")
    all_t = list_templates()
    st.info(f"**{len(all_t)}** template(s) registered")
    if st.button("🗑 Reset Studio State", use_container_width=True): reset_state(); st.rerun()

st.markdown("# 📚 Template Library")
st.caption("Browse, search, and download all registered templates")
st.markdown("---")

all_templates = list_templates()

if not all_templates:
    st.info("No templates registered yet. Use **Register** to add your own or "
            "**Create** to generate built-in starter templates.")
    st.stop()

# ── Stats ─────────────────────────────────────────────────────────────────────
type_counts = {}
for t in all_templates:
    tp = t.get("type", "other")
    type_counts[tp] = type_counts.get(tp, 0) + 1

cols = st.columns(len(type_counts) + 1)
cols[0].metric("Total Templates", len(all_templates))
for i, (tp, cnt) in enumerate(sorted(type_counts.items()), start=1):
    cols[i].metric(f"{TYPE_ICONS.get(tp,'')} {tp.title()}", cnt)

st.markdown("---")

# ── Filters ───────────────────────────────────────────────────────────────────
c1, c2, c3 = st.columns([3, 2, 2])
with c1:
    search = st.text_input("Search by name or tag", placeholder="e.g., ATR, district, survey…")
with c2:
    type_filter = st.selectbox("Filter by type", ["All types"] + list(TEMPLATE_TYPES.keys()))
with c3:
    app_ids = sorted(set(t.get("app_id","") for t in all_templates))
    app_filter = st.selectbox("Filter by owner/app", ["All"] + app_ids)

# Apply filters
filtered = all_templates
if search:
    s = search.lower()
    filtered = [t for t in filtered
                if s in t.get("name","").lower()
                or any(s in tag.lower() for tag in t.get("tags",[]))]
if type_filter != "All types":
    filtered = [t for t in filtered if t.get("type") == type_filter]
if app_filter != "All":
    filtered = [t for t in filtered if t.get("app_id") == app_filter]

st.markdown(f"### Showing {len(filtered)} template(s)")

if not filtered:
    st.warning("No templates match your filters.")
    st.stop()

# ── Template cards ────────────────────────────────────────────────────────────
for t in filtered:
    path = Path(t.get("path",""))
    exists = path.exists()
    tp = t.get("type","other")
    icon = TYPE_ICONS.get(tp,"📄")
    tags_str = " · ".join(f"`{tag}`" for tag in t.get("tags",[]))

    with st.expander(f"{icon} **{t.get('name','')}**  ·  {tp.upper()}  "
                     + ("✅" if exists else "⚠️ file missing"),
                     expanded=False):
        c1, c2 = st.columns([5, 2])
        with c1:
            st.write(t.get("description","") or "(no description)")
            if tags_str:
                st.markdown(f"Tags: {tags_str}")
            st.caption(f"App: **{t.get('app_id','')}** · Registered: {t.get('registered','')}"
                       + (f" · Path: `{t.get('path','')}`" if not exists else ""))
        with c2:
            if exists:
                with open(path, "rb") as f:
                    file_bytes = f.read()
                mime = MIME_TYPES.get(tp, "application/octet-stream")
                st.download_button(
                    f"⬇ Download {path.name}",
                    data=file_bytes,
                    file_name=path.name,
                    mime=mime,
                    use_container_width=True,
                    key=f"dl_{t.get('id','')}",
                )
            else:
                st.warning("File not found")
            if st.button("🗑 Remove from library", key=f"rm_{t.get('id','')}",
                         use_container_width=True):
                remove_template(t.get("name",""), t.get("app_id"))
                st.success(f"Removed **{t.get('name','')}** from library.")
                st.rerun()
