"""Nalanda-Oxford Studio Backend Package with Pydantic v1/v2 & offline sandbox compatibility."""

from __future__ import annotations

from typing import Any
import pydantic
import pydantic.main

if not hasattr(pydantic, "field_validator"):
    def _config_dict(**kwargs: Any) -> dict[str, Any]:
        return dict(kwargs)

    def _field_validator(*fields: str, mode: str = "after", **kwargs: Any) -> Any:
        pre = mode == "before"
        return pydantic.validator(*fields, pre=pre, allow_reuse=True)

    pydantic.ConfigDict = _config_dict  # type: ignore[attr-defined]
    pydantic.field_validator = _field_validator  # type: ignore[attr-defined]

    _orig_meta_new = pydantic.main.ModelMetaclass.__new__

    def _compat_meta_new(mcs: Any, name: str, bases: tuple[Any, ...], namespace: dict[str, Any], **kwargs: Any) -> Any:
        mc = namespace.get("model_config")
        if isinstance(mc, dict) and "Config" not in namespace:
            cfg_attrs: dict[str, Any] = {}
            if "extra" in mc:
                cfg_attrs["extra"] = mc["extra"]
            if mc.get("populate_by_name"):
                cfg_attrs["allow_population_by_field_name"] = True
            namespace["Config"] = type("Config", (), cfg_attrs)
        return _orig_meta_new(mcs, name, bases, namespace, **kwargs)

    pydantic.main.ModelMetaclass.__new__ = staticmethod(_compat_meta_new)  # type: ignore[assignment]
    pydantic.main.ModelMetaclass.model_fields = property(lambda cls: cls.__fields__)  # type: ignore[attr-defined]

    if not hasattr(pydantic.BaseModel, "model_dump"):
        pydantic.BaseModel.model_dump = lambda self, **kw: self.dict(**kw)  # type: ignore[attr-defined]
    if not hasattr(pydantic.BaseModel, "model_dump_json"):
        pydantic.BaseModel.model_dump_json = lambda self, **kw: self.json(**kw)  # type: ignore[attr-defined]
    if not hasattr(pydantic.BaseModel, "model_validate"):
        pydantic.BaseModel.model_validate = classmethod(lambda cls, obj, **kw: cls.parse_obj(obj))  # type: ignore[attr-defined]
    if not hasattr(pydantic.BaseModel, "model_validate_json"):
        pydantic.BaseModel.model_validate_json = classmethod(lambda cls, raw, **kw: cls.parse_raw(raw))  # type: ignore[attr-defined]
    if not hasattr(pydantic.BaseModel, "model_fields"):
        pydantic.BaseModel.model_fields = property(lambda self: self.__fields__)  # type: ignore[attr-defined]
    if not hasattr(pydantic.BaseModel, "model_copy"):
        pydantic.BaseModel.model_copy = lambda self, **kw: self.copy(**kw)  # type: ignore[attr-defined]
