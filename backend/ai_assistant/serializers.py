"""Validate chat messages and frontend-reported state without touching a database."""

from rest_framework import serializers
import json

from core.liveability_v3_content import (
    LIVEABILITY_V3_FACTOR_KEYS,
    LIVEABILITY_V3_FILTERS,
)

from .constants import FACTOR_ALIASES, SUPPORTED_FACTORS
from .validators import validate_factors, validate_year


CONTEXT_FACTORS = frozenset(LIVEABILITY_V3_FACTOR_KEYS)
CONTEXT_HARD_LIMITS = CONTEXT_FACTORS | frozenset(
    item["key"] for item in LIVEABILITY_V3_FILTERS
)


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


class CanonicalFactorListField(serializers.ListField):
    child = serializers.ChoiceField(choices=LIVEABILITY_V3_FACTOR_KEYS)

    def to_internal_value(self, data):
        value = super().to_internal_value(data)
        if len(set(value)) != len(value):
            raise serializers.ValidationError("Factor keys must not be duplicated.")
        return value


class CanonicalFactorMapField(serializers.DictField):
    """A factor-keyed map using only the Iteration 3 public identifiers."""

    def to_internal_value(self, data):
        value = super().to_internal_value(data)
        invalid = set(value) - CONTEXT_FACTORS
        if invalid:
            raise serializers.ValidationError(
                f"Unsupported factor key(s): {', '.join(sorted(invalid))}."
            )
        return value


class AreaReferenceSerializer(StrictSerializer):
    code = StringField(max_length=40, required=False)
    name = StringField(max_length=120, required=False)

    def validate(self, attrs):
        if not attrs:
            raise serializers.ValidationError("Provide an area code or name.")
        return attrs


class PersonalisedAreaResultSerializer(StrictSerializer):
    area_code = StringField(max_length=40, required=False)
    area_name = StringField(max_length=120, required=False)
    liveability_score = serializers.FloatField(
        min_value=0, max_value=100, required=False, allow_null=True,
    )
    rank = serializers.IntegerField(min_value=1, required=False, allow_null=True)
    is_top_5 = serializers.BooleanField(required=False)
    outside_preferred_range = serializers.BooleanField(required=False)
    factor_matches = CanonicalFactorMapField(
        child=serializers.FloatField(min_value=0, max_value=100, allow_null=True),
        required=False,
    )
    no_data_factors = CanonicalFactorListField(required=False)

    def validate(self, attrs):
        if "area_code" not in attrs and "area_name" not in attrs:
            raise serializers.ValidationError("Provide an area code or name for each result.")
        return attrs


class PersonalisedResultsSerializer(StrictSerializer):
    areas = PersonalisedAreaResultSerializer(many=True, required=False)


class PersonalisedContextSerializer(StrictSerializer):
    """Optional frontend snapshot; every member is independently optional."""

    year = YearField(required=False, allow_null=True)
    selected_area = AreaReferenceSerializer(required=False, allow_null=True)
    comparison_areas = AreaReferenceSerializer(many=True, required=False)
    selected_factors = CanonicalFactorListField(required=False)
    preferences = CanonicalFactorMapField(
        child=serializers.JSONField(allow_null=True), required=False,
    )
    importance = CanonicalFactorMapField(
        child=serializers.IntegerField(min_value=1, max_value=5), required=False,
    )
    hard_limits = serializers.DictField(
        child=serializers.JSONField(allow_null=True), required=False,
    )
    results = PersonalisedResultsSerializer(required=False)

    def validate_hard_limits(self, value):
        invalid = set(value) - CONTEXT_HARD_LIMITS
        if invalid:
            raise serializers.ValidationError(
                f"Unsupported hard-limit key(s): {', '.join(sorted(invalid))}."
            )
        return value

    def validate(self, value):
        try:
            encoded = json.dumps(value, allow_nan=False)
        except (TypeError, ValueError):
            raise serializers.ValidationError("Context must contain finite JSON values.") from None
        if len(encoded) > 16000 or len(value.get("comparison_areas", [])) > 2:
            raise serializers.ValidationError("Please send a smaller context snapshot.")
        return value


class ChatRequestSerializer(StrictSerializer):
    message = StringField(max_length=4000, allow_blank=False)
    context = PersonalisedContextSerializer(required=False, allow_null=True)
    ui_state = UIStateSerializer(required=False)
    reset_context = serializers.BooleanField(default=False)
