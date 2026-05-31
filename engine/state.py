"""Session state for APP-010 Template Studio."""
from dataclasses import dataclass, field
from typing import Dict, List, Tuple
import streamlit as st

_KEY = "studio_state"


@dataclass
class _State:
    # {built_in_key: (filename, bytes)} — newly generated templates ready for download
    generated: Dict[str, Tuple[str, bytes]] = field(default_factory=dict)
    # IDs of templates selected for export
    selected_export: List[str] = field(default_factory=list)


def init_state():
    if _KEY not in st.session_state:
        st.session_state[_KEY] = _State()


def reset_state():
    st.session_state[_KEY] = _State()


def _s() -> _State:
    return st.session_state[_KEY]


def store_generated(key: str, filename: str, content: bytes):
    _s().generated[key] = (filename, content)


def get_generated(key: str):
    return _s().generated.get(key)


def set_export_selection(ids: List[str]):
    _s().selected_export = ids


def get_export_selection() -> List[str]:
    return _s().selected_export
