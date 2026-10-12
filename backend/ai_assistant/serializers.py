"""Validate chat messages and frontend-reported state without touching a database."""

from rest_framework import serializers
import json

from core.liveability_v3_content import LIVEABILITY_V3_FACTOR_KEYS, LIVEABILITY_V3_FILTERS

from .constants import FACTOR_ALIASES, SUPPORTED_FACTORS
from .validators import validate_factors, validate_year


class StrictSerializer(serializers.Serializer):
    def to_internal_value(self, data):
        if not isinstance(data, dict):
            raise serializers.ValidationError({"non_field_errors": ["Expected a JSON object."]})
        if data.keys() - self.fields.keys():
            raise serializers.ValidationError({"non_field_errors": ["The request contains unsupported fields."]})
        return super().to_internal_value(data)


class StringField(serializers.CharField):
    def to_internal_value(self, data):
        if not isinstance(data, str):
            raise serializers.ValidationError("Expected a string.")
        return super().to_internal_value(data)


class YearField(serializers.Field):
    def to_internal_value(self, data):
        try:
            validate_year(data)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc)) from None
        return data


class UIStateSerializer(StrictSerializer):
    """A full UI snapshot; omitted fields are unknown, not assumed defaults."""

    selected_area = StringField(max_length=120, required=False, allow_null=True)
    sa2_code = StringField(min_length=9, max_length=9, required=False, allow_null=True)
    year = YearField(required=False, allow_null=True)
    active_factors = serializers.ListField(
        child=serializers.ChoiceField(choices=sorted(SUPPORTED_FACTORS | FACTOR_ALIASES.keys())),
        max_length=8, required=False, allow_null=True,
    )

    def validate_sa2_code(self, value):
        if value is not None and not (value.isascii() and value.isdigit()):
            raise serializers.ValidationError("SA2 code must contain nine digits.")
        return value

    def validate_active_factors(self, value):
        try:
            validate_factors(value)
        except ValueError as exc:
            raise serializers.ValidationError(str(exc)) from None
        return [FACTOR_ALIASES.get(factor, factor) for factor in value] if value is not None else None


class AreaContextSerializer(StrictSerializer):
    code = StringField(max_length=9, required=False, allow_null=True)
    name = StringField(max_length=120, required=False, allow_null=True)


class PersonalisedContextSerializer(StrictSerializer):
    """Bounded display context, never SQL, executable actions or model instructions."""

    year = YearField(required=False, allow_null=True)
    selected_area = AreaContextSerializer(required=False, allow_null=True)
    comparison_areas = AreaContextSerializer(many=True, required=False)
    selected_factors = serializers.ListField(
        child=serializers.ChoiceField(choices=LIVEABILITY_V3_FACTOR_KEYS), max_length=7, required=False)
    preferences = serializers.JSONField(required=False)
    importance = serializers.JSONField(required=False)
    hard_limits = serializers.JSONField(required=False)
    results = serializers.JSONField(required=False)

    def validate(self, value):
        try:
            encoded = json.dumps(value, allow_nan=False)
        except (TypeError, ValueError):
            raise serializers.ValidationError("Context must contain finite JSON values.") from None
        if len(encoded) > 16000 or len(value.get("comparison_areas", [])) > 2:
            raise serializers.ValidationError("Please send a smaller context snapshot.")
        for field in ("preferences", "importance", "hard_limits"):
            item = value.get(field, {})
            keys = {entry["key"] for entry in LIVEABILITY_V3_FILTERS} if field == "hard_limits" else set(LIVEABILITY_V3_FACTOR_KEYS)
            if not isinstance(item, dict) or item.keys() - keys:
                raise serializers.ValidationError(f"Unsupported {field} fields.")
        return value


class ChatRequestSerializer(StrictSerializer):
    message = StringField(max_length=4000, allow_blank=False)
    ui_state = UIStateSerializer(required=False)
    context = PersonalisedContextSerializer(required=False)
    reset_context = serializers.BooleanField(default=False)
