import os
import typing
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, get_args, get_origin

from pydantic import BaseModel, Field
from pydantic.fields import FieldInfo
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
    QFrame,
)

from qfluentwidgets import CheckBox, ComboBox, DoubleSpinBox, LineEdit, PushButton, Slider, SpinBox

from application.ui.components import FONT_FAMILY, FontSize, get_theme_color


_MODEL_EXTS = {".pt", ".onnx", ".pth", ".bin", ".h5", ".pb"}
_MODELS_DIR = Path(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "models")))


def _get_available_models() -> list:
    if not _MODELS_DIR.is_dir():
        return []
    return sorted(
        m.name for m in _MODELS_DIR.iterdir()
        if m.suffix.lower() in _MODEL_EXTS
    )


def _field_stylesheet() -> str:
    bg = get_theme_color("bg_input")
    text = get_theme_color("text_primary")
    border = get_theme_color("border_subtle")
    border_focus = get_theme_color("border_focus")
    muted = get_theme_color("text_muted")
    return f"""
        QFrame#field-row {{
            background: transparent;
        }}
        QLabel#field-label {{
            color: {text};
            font-size: {FontSize.BODY}px;
            font-weight: 600;
            background: transparent;
        }}
        QLabel#field-desc {{
            color: {muted};
            font-size: {FontSize.CAPTION}px;
            background: transparent;
        }}
    """


def _input_stylesheet() -> str:
    bg = get_theme_color("bg_input")
    text = get_theme_color("text_primary")
    border = get_theme_color("border_subtle")
    return f"""
        LineEdit, SpinBox, DoubleSpinBox, ComboBox {{
            background: {bg};
            color: {text};
            border: 1px solid {border};
            border-radius: 4px;
            padding: 4px 8px;
            font-family: {FONT_FAMILY};
            font-size: {FontSize.BODY}px;
        }}
        LineEdit:focus, SpinBox:focus, DoubleSpinBox:focus, ComboBox:focus {{
            border: 1px solid {get_theme_color('border_focus')};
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


def _make_slider_row(spin, sl):
    """Pair a spinbox with a slider, both synced."""
    container = QWidget()
    container.setStyleSheet("background: transparent;")
    cl = QHBoxLayout(container)
    cl.setContentsMargins(0, 0, 0, 0)
    cl.setSpacing(10)

    value_lbl = QLabel()
    value_lbl.setFixedWidth(50)
    value_lbl.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
    value_lbl.setStyleSheet(
        f"color: {get_theme_color('text_primary')}; font-family: {FONT_FAMILY}; "
        f"font-size: {FontSize.BODY}px; background: transparent;"
    )

    cl.addWidget(spin)
    cl.addWidget(sl, 1)
    cl.addWidget(value_lbl)

    def sync_spin(v):
        sl.blockSignals(True)
        sl.setValue(int(v * 1000))
        sl.blockSignals(False)
        value_lbl.setText(f"{v:.3f}")

    def sync_slider(v):
        val = v / 1000.0
        spin.blockSignals(True)
        spin.setValue(val)
        spin.blockSignals(False)
        value_lbl.setText(f"{val:.3f}")

    spin.valueChanged.connect(sync_spin)
    sl.valueChanged.connect(sync_slider)
    sync_spin(spin.value())

    return container


def make_field_widget(
    field_name: str,
    field_info: FieldInfo,
    current_value: Any,
    compact: bool = False,
    parent=None,
) -> Tuple[QWidget, callable]:
    """
    Build a flat PyQt6 widget for a single Pydantic field.
    Returns (widget_row, getter_function).
    For Optional fields, wraps the input with an enable/disable toggle.
    """
    container = QFrame()
    container.setObjectName("field-row")
    container.setStyleSheet(_field_stylesheet())

    layout = QVBoxLayout(container)
    layout.setContentsMargins(0, 4, 0, 4)
    layout.setSpacing(3)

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
    input_ss = _input_stylesheet()

    origin = get_origin(field_type)

    if _is_literal(field_type):
        values = _get_literal_values(field_type)
        cb = ComboBox()
        cb.addItems([str(v) for v in values])
        cb.setStyleSheet(input_ss)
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
        cb = CheckBox()
        cb.setChecked(bool(current_value) if current_value is not None else False)
        cb.setText("Enabled" if current_value else "Disabled")
        cb.setStyleSheet(
            f"CheckBox {{ color: {get_theme_color('text_primary')}; background: transparent; font-size: {FontSize.BODY}px; }}"
        )
        cb.stateChanged.connect(
            lambda s, c=cb: c.setText("Enabled" if s else "Disabled")
        )
        widget = cb

        def _getter(c=cb):
            return c.isChecked()

        getter = _getter

    elif field_type is int or origin is int:
        min_v = meta.get("min", 0)
        max_v = meta.get("max", 999999)
        sp = SpinBox()
        sp.setRange(min_v, max_v)
        sp.setValue(int(current_value) if current_value is not None else 0)
        sp.setFixedWidth(120)
        sp.setStyleSheet(input_ss)

        widget = sp

        def _getter(s=sp):
            return s.value()

        getter = _getter

    elif field_type is float:
        cur_val = float(current_value) if current_value is not None else 0.0
        min_v = meta.get("min", 0.0)
        max_v = meta.get("max", max(1.0, cur_val * 2))
        sp = DoubleSpinBox()
        sp.setRange(min_v, max_v)
        sp.setDecimals(3)
        sp.setSingleStep(0.01)
        sp.setValue(cur_val)
        sp.setFixedWidth(120)
        sp.setStyleSheet(input_ss)

        sl = Slider(Qt.Orientation.Horizontal)
        sl.setRange(int(min_v * 1000), int(max_v * 1000))
        sl.setValue(int(cur_val * 1000))
        sl.setStyleSheet(
            f"Slider::groove:horizontal {{ background: {get_theme_color('border_subtle')}; height: 4px; border-radius: 2px; }}"
            f"Slider::handle:horizontal {{ background: {get_theme_color('accent')}; width: 14px; height: 14px; "
            f"margin: -5px 0; border-radius: 7px; }}"
            f"Slider::sub-page:horizontal {{ background: {get_theme_color('accent')}; border-radius: 2px; }}"
        )

        widget = _make_slider_row(sp, sl)

        def _getter(s=sp):
            return s.value()

        getter = _getter

    elif origin is list or origin is List or field_type is list:
        le = LineEdit()
        if current_value:
            le.setText(json.dumps(current_value))
        le.setPlaceholderText("e.g. [100, 200, 300]")
        le.setStyleSheet(input_ss)

        def _getter(l=le):
            raw = l.text().strip()
            if not raw:
                return []
            try:
                parsed = json.loads(raw)
                if isinstance(parsed, list):
                    return parsed
            except (json.JSONDecodeError, ValueError):
                pass
            items = [x.strip() for x in raw.replace("[", "").replace("]", "").split(",")]
            inner_type = (
                get_args(field_info.annotation)[0]
                if get_args(field_info.annotation)
                else str
            )
            if inner_type is int:
                return [int(x) for x in items if x]
            elif inner_type is float:
                return [float(x) for x in items if x]
            return items

        widget = le
        getter = _getter

    elif field_type is str and field_name == "model":
        models = _get_available_models()
        cb = ComboBox()
        if models:
            items = list(models)
            cur = str(current_value) if current_value is not None else ""
            if cur and cur not in items:
                items.insert(0, cur)
            cb.addItems(items)
            idx = cb.findText(cur)
            if idx >= 0:
                cb.setCurrentIndex(idx)
        else:
            cb.addItems([str(current_value) if current_value is not None else ""])
        cb.setStyleSheet(input_ss)

        def _getter(c=cb):
            return c.currentText().strip()

        widget = cb
        getter = _getter

    else:
        le = LineEdit()
        le.setText(str(current_value) if current_value is not None else "")
        le.setPlaceholderText(f"Enter {field_name}")
        le.setStyleSheet(input_ss)

        def _getter(l=le):
            return l.text()

        widget = le
        getter = _getter

    if getter is not None and widget is not None:
        if is_opt:
            enable_cb = CheckBox("Set")
            enable_cb.setChecked(current_value is not None)
            enable_cb.setStyleSheet(
                f"CheckBox {{ color: {get_theme_color('text_secondary')}; background: transparent; font-size: {FontSize.CAPTION}px; }}"
            )
            inner.addWidget(enable_cb)

            def _toggle_enabled(checked, w=widget, cb=enable_cb):
                w.setEnabled(bool(checked))
                if not checked:
                    cb.setText("Set")
                else:
                    cb.setText("Set")

            enable_cb.stateChanged.connect(_toggle_enabled)
            widget.setEnabled(current_value is not None)

            raw_getter = getter
            def _opt_getter(cb=enable_cb, g=raw_getter):
                if not cb.isChecked():
                    return None
                return g()

            getter = _opt_getter

        inner.addWidget(widget)
        inner.addStretch()
        layout.addLayout(inner)

    return container, getter


def make_nested_form(
    model_instance: BaseModel,
    compact: bool = True,
    parent=None,
) -> Tuple[QWidget, callable]:
    """
    Build a flat form for an entire Pydantic model.
    Nested BaseModel fields are rendered inline with indent — no border boxes.
    Optional nested models that are None show a "Create" button.
    Returns (scroll_content, getter_dict).
    """
    container = QWidget()
    container.setStyleSheet("background: transparent;")

    layout = QVBoxLayout(container)
    layout.setContentsMargins(0, 0, 0, 0)
    layout.setSpacing(4)

    getters: Dict[str, callable] = {}
    nested_widgets: Dict[str, Tuple[QWidget, callable, QWidget]] = {}

    def _build_nested(field_name, inner_type, current_value, parent_layout, getters_ref):
        nested_container = QWidget()
        nested_container.setStyleSheet("background: transparent;")
        nested_layout = QVBoxLayout(nested_container)
        nested_layout.setContentsMargins(12, 4, 0, 4)
        nested_layout.setSpacing(2)

        sub_title = field_name.replace("_", " ").title()
        sub_label = QLabel(sub_title)
        sub_label.setStyleSheet(
            f"color: {get_theme_color('text_secondary')}; font-size: {FontSize.CAPTION}px; font-weight: 700; "
            f"letter-spacing: 1px; background: transparent; padding-top: 6px;"
        )
        nested_layout.addWidget(sub_label)

        sub_widget, sub_collect = make_nested_form(current_value, compact=True)
        getters_ref[field_name] = sub_collect
        nested_layout.addWidget(sub_widget)
        parent_layout.addWidget(nested_container)
        return nested_container

    for field_name, field_info in model_instance.model_fields.items():
        current_value = getattr(model_instance, field_name, None)
        field_type = field_info.annotation

        is_opt = _is_optional(field_type)
        if is_opt:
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
            _build_nested(field_name, inner_type, current_value, layout, getters)
        elif is_nested and is_opt and current_value is None:
            wrapper = QWidget()
            wrapper.setStyleSheet("background: transparent;")
            wrapper_l = QVBoxLayout(wrapper)
            wrapper_l.setContentsMargins(0, 0, 0, 0)
            wrapper_l.setSpacing(2)

            sub_title = field_name.replace("_", " ").title()
            sub_label = QLabel(sub_title)
            sub_label.setStyleSheet(
                f"color: {get_theme_color('text_secondary')}; font-size: {FontSize.CAPTION}px; font-weight: 700; "
                f"letter-spacing: 1px; background: transparent; padding-top: 6px;"
            )
            wrapper_l.addWidget(sub_label)

            def _create_nested(f=field_name, it=inner_type, w=wrapper, wl=wrapper_l):
                instance = it()
                for i in reversed(range(wl.count())):
                    item = wl.itemAt(i)
                    if item.widget():
                        item.widget().deleteLater()
                    elif item.layout():
                        self_layout = item.layout()
                        self_layout.deleteLater()
                sub_label2 = QLabel(f.replace("_", " ").title())
                sub_label2.setStyleSheet(
                    f"color: {get_theme_color('text_secondary')}; font-size: {FontSize.CAPTION}px; font-weight: 700; "
                    f"letter-spacing: 1px; background: transparent; padding-top: 6px;"
                )
                wl.addWidget(sub_label2)
                _build_nested(f, it, instance, wl, getters)

            create_btn = qfluentwidgets.PushButton(f"+ {sub_title}")
            create_btn.setFixedHeight(28)
            create_btn.setFixedWidth(140)
            create_btn.setStyleSheet(
                f"PushButton {{ color: {get_theme_color('accent')}; background: transparent; "
                f"font-size: {FontSize.CAPTION}px; font-weight: 600; border: none; }}"
            )
            create_btn.clicked.connect(_create_nested)
            wrapper_l.addWidget(create_btn)

            getters[field_name] = lambda: None
            layout.addWidget(wrapper)
        else:
            w, g = make_field_widget(field_name, field_info, current_value, compact=compact)
            getters[field_name] = g
            layout.addWidget(w)

    layout.addStretch()

    def collect_values() -> dict:
        result = {}
        for key, getter in getters.items():
            if callable(getter):
                val = getter()
                result[key] = val
        return result

    return container, collect_values
