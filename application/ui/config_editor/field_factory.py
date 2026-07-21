import typing
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple, get_args, get_origin

from pydantic import BaseModel, Field
from pydantic.fields import FieldInfo
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDoubleSpinBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSlider,
    QSpinBox,
    QVBoxLayout,
    QWidget,
    QFrame,
)

from application.ui.theme import ThemeManager


FIELD_STYLE = """
QWidget#field-row {{
    background: transparent;
}}
QLabel#field-label {{
    font-size: 12px;
    font-weight: 500;
    color: {text_primary};
}}
QLabel#field-desc {{
    font-size: 10px;
    color: {text_muted};
    padding-top: 1px;
}}
"""


def _is_literal(tp) -> bool:
    return get_origin(tp) is typing.Literal


def _get_literal_values(tp) -> list:
    return get_args(tp)


def _is_optional(tp) -> bool:
    return get_origin(tp) is typing.Union and type(None) in get_args(tp)


def _unwrap_optional(tp):
    args = get_args(tp)
    return next(a for a in args if a is not type(None))


def _get_field_meta(field_info: FieldInfo) -> Dict[str, Any]:
    meta: Dict[str, Any] = {}
    if hasattr(field_info, "ge") and field_info.ge is not None:
        meta["min"] = field_info.ge
    if hasattr(field_info, "le") and field_info.le is not None:
        meta["max"] = field_info.le
    if hasattr(field_info, "gt") and field_info.gt is not None:
        meta["exclusive_min"] = field_info.gt
    if hasattr(field_info, "lt") and field_info.lt is not None:
        meta["exclusive_max"] = field_info.lt
    if hasattr(field_info, "description") and field_info.description:
        meta["description"] = field_info.description
    return meta


def make_field_widget(
    field_name: str,
    field_info: FieldInfo,
    current_value: Any,
    parent=None,
) -> Tuple[QWidget, callable]:
    """
    Build a PyQt6 widget for a single Pydantic field.
    Returns (widget_row, getter_function) where getter() returns the current value.
    """
    container = QFrame()
    container.setObjectName("field-row")
    container.setStyleSheet(FIELD_STYLE.format(
        text_primary=ThemeManager.text_primary(),
        text_muted=ThemeManager.text_muted(),
    ))

    layout = QVBoxLayout(container)
    layout.setContentsMargins(0, 6, 0, 6)
    layout.setSpacing(2)

    meta = _get_field_meta(field_info)
    desc = meta.get("description", "")
    label_text = field_name.replace("_", " ").title()
    label = QLabel(label_text)
    label.setObjectName("field-label")
    layout.addWidget(label)

    if desc:
        desc_label = QLabel(desc)
        desc_label.setObjectName("field-desc")
        layout.addWidget(desc_label)

    inner = QHBoxLayout()
    inner.setSpacing(8)

    field_type = field_info.annotation
    is_opt = _is_optional(field_type)
    if is_opt:
        field_type = _unwrap_optional(field_type)

    widget = None
    getter = None

    origin = get_origin(field_type)

    if _is_literal(field_type):
        values = _get_literal_values(field_type)
        cb = QComboBox()
        cb.addItems([str(v) for v in values])
        idx = cb.findText(str(current_value))
        if idx >= 0:
            cb.setCurrentIndex(idx)

        def _getter(c=cb):
            val = c.currentText()
            for v in values:
                if str(v) == val:
                    return v
            return val

        widget = cb
        getter = _getter

    elif field_type is bool:
        cb = QCheckBox()
        cb.setChecked(bool(current_value) if current_value is not None else False)
        cb.setText("Enabled" if current_value else "Disabled")
        cb.stateChanged.connect(lambda s, c=cb: c.setText("Enabled" if s else "Disabled"))
        widget = cb

        def _getter(c=cb):
            return c.isChecked()

        getter = _getter

    elif field_type is int or (origin is int):
        min_v = meta.get("min", 0)
        max_v = meta.get("max", 999999)
        sp = QSpinBox()
        sp.setRange(min_v, max_v)
        sp.setValue(int(current_value) if current_value is not None else 0)
        sp.setFixedWidth(120)

        widget = sp

        def _getter(s=sp):
            return s.value()

        getter = _getter

    elif field_type is float:
        cur_val = float(current_value) if current_value is not None else 0.0
        min_v = meta.get("min", 0.0)
        max_v = meta.get("max", max(1.0, cur_val * 2))
        sp = QDoubleSpinBox()
        sp.setRange(min_v, max_v)
        sp.setDecimals(3)
        sp.setSingleStep(0.01)
        sp.setValue(float(current_value) if current_value is not None else 0.0)
        sp.setFixedWidth(120)

        sl = QSlider(Qt.Orientation.Horizontal)
        sl.setRange(int(min_v * 1000), int(max_v * 1000))
        sl.setValue(int(float(current_value) * 1000) if current_value is not None else 0)
        sl.valueChanged.connect(lambda v, s=sp: s.setValue(v / 1000.0))
        sp.valueChanged.connect(lambda v, s=sl: s.setValue(int(v * 1000)))

        container_w = QWidget()
        cl = QHBoxLayout(container_w)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.addWidget(sp)
        cl.addWidget(sl, 1)

        widget = container_w

        def _getter(s=sp):
            return s.value()

        getter = _getter

    elif origin is list or origin is List or field_type is list:
        le = QLineEdit()
        if current_value:
            import json
            le.setText(json.dumps(current_value))
        le.setPlaceholderText("e.g. [100, 200, 300]")

        def _getter(l=le):
            raw = l.text().strip()
            if not raw:
                return []
            try:
                import json
                parsed = json.loads(raw)
                if isinstance(parsed, list):
                    return parsed
            except (json.JSONDecodeError, ValueError):
                pass
            items = [x.strip() for x in raw.replace("[", "").replace("]", "").split(",")]
            inner_type = get_args(field_info.annotation)[0] if get_args(field_info.annotation) else str
            if inner_type is int:
                return [int(x) for x in items if x]
            elif inner_type is float:
                return [float(x) for x in items if x]
            return items

        widget = le
        getter = _getter

    else:
        le = QLineEdit()
        le.setText(str(current_value) if current_value is not None else "")
        le.setPlaceholderText(f"Enter {field_name}")

        def _getter(l=le):
            return l.text()

        widget = le
        getter = _getter

    if getter is not None and widget is not None:
        if inner.count() == 0:
            inner.addWidget(widget)
        inner.addStretch()
        layout.addLayout(inner)

    return container, getter


def make_nested_form(model_instance: BaseModel, parent=None) -> Tuple[QWidget, callable]:
    """
    Build a form for an entire Pydantic model.
    Returns (scroll_content, getter_dict) where getter_dict maps field names to getter functions.
    """
    container = QFrame()
    container.setObjectName("config-card")
    container.setStyleSheet(f"""
    QFrame#config-card {{
        background-color: {ThemeManager.card_bg()};
        border: 1px solid {ThemeManager.card_border()};
        border-radius: 10px;
        padding: 16px;
    }}
    """)

    layout = QVBoxLayout(container)
    layout.setContentsMargins(16, 12, 16, 12)
    layout.setSpacing(2)

    getters: Dict[str, callable] = {}

    for field_name, field_info in model_instance.model_fields.items():
        current_value = getattr(model_instance, field_name, None)
        field_type = field_info.annotation

        if _is_optional(field_type):
            inner_type = _unwrap_optional(field_type)
        else:
            inner_type = field_type

        origin = get_origin(inner_type)

        is_nested = (
            isinstance(inner_type, type)
            and issubclass(inner_type, BaseModel)
        ) or (
            origin is not None
            and hasattr(origin, "__bases__")
            and BaseModel in origin.__bases__
        )

        if is_nested and current_value is not None:
            sub_container = QFrame()
            sub_container.setStyleSheet(f"""
            QFrame {{
                background-color: {ThemeManager.surface()};
                border: 1px solid {ThemeManager.card_border()};
                border-radius: 8px;
                padding: 8px;
                margin: 4px 0;
            }}
            """)
            sub_layout = QVBoxLayout(sub_container)
            sub_layout.setContentsMargins(12, 8, 12, 8)

            sub_title = field_name.replace("_", " ").title()
            sub_label = QLabel(sub_title)
            sub_label.setStyleSheet(
                f"font-size: 11px; font-weight: 600; color: {ThemeManager.text_muted()}; text-transform: uppercase; letter-spacing: 1px;"
            )
            sub_layout.addWidget(sub_label)

            if current_value:
                sub_widget, sub_collect = make_nested_form(current_value)
                getters[field_name] = sub_collect
                sub_layout.addWidget(sub_widget)
            layout.addWidget(sub_container)
        else:
            w, g = make_field_widget(field_name, field_info, current_value)
            getters[field_name] = g
            layout.addWidget(w)

    layout.addStretch()

    def collect_values() -> dict:
        result = {}
        for key, getter in getters.items():
            if callable(getter):
                val = getter()
                if isinstance(val, dict):
                    result[key] = val
                else:
                    result[key] = val
        return result

    return container, collect_values
