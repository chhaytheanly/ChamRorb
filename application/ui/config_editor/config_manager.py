import os
from typing import Optional, Type, TypeVar

import yaml
from pydantic import BaseModel
from PyQt6.QtCore import QObject, pyqtSignal


T = TypeVar("T", bound=BaseModel)


class ConfigManager(QObject):
    """
    Reads/writes YAML config files through Pydantic models.
    Emits config_saved when the UI saves changes, so other components (vision thread)
    can hot-reload without restarting the app.

    Usage:
        cm = ConfigManager("configs/detector.yaml", DetectorConfig)
        cm.load() → DetectorConfig instance
        cm.save(instance) → writes YAML, emits config_saved
    """

    config_saved = pyqtSignal(str, object)

    def __init__(self, yaml_path: str, schema_class: Type[T], parent=None):
        super().__init__(parent)
        self.yaml_path = yaml_path
        self.schema_class = schema_class
        self._current: Optional[T] = None

    def load(self) -> T:
        if not os.path.exists(self.yaml_path):
            self._current = self.schema_class()
            return self._current
        with open(self.yaml_path, "r") as f:
            raw = yaml.safe_load(f) or {}
        self._current = self.schema_class(**raw)
        return self._current

    def save(self, instance: T):
        with open(self.yaml_path, "w") as f:
            yaml.dump(
                instance.model_dump(exclude_none=True, exclude_unset=False),
                f,
                default_flow_style=False,
                sort_keys=False,
                allow_unicode=True,
            )
        self._current = instance
        self.config_saved.emit(self.yaml_path, instance)

    @property
    def current(self) -> Optional[T]:
        return self._current
