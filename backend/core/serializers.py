from rest_framework import serializers

from .liveability_constants import (
    FACTOR_DEFINITIONS,
    SUPPORTED_YEARS,
    WEIGHT_MAX,
    WEIGHT_MIN,
)
from .models import TeamMember


class TeamMemberSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeamMember
        fields = [
            "id",
            "name",
            "role",
            "bio",
            "image_url",
            "display_order",
        ]


class StrictIntegerField(serializers.IntegerField):
    def to_internal_value(self, data):
        if type(data) is not int:
            self.fail("invalid")

        return super().to_internal_value(data)


class LiveabilityCalculationSerializer(serializers.Serializer):
    year = StrictIntegerField()
    weights = serializers.DictField()

    def validate_year(self, value):
        if value not in SUPPORTED_YEARS:
            raise serializers.ValidationError(
                "Year must be one of the temporarily supported years."
            )

        return value

    def validate_weights(self, value):
        expected_factors = set(FACTOR_DEFINITIONS)
        received_factors = set(value)
        missing_factors = expected_factors - received_factors
        extra_factors = received_factors - expected_factors
        errors = {}

        for factor in sorted(missing_factors):
            errors[factor] = ["This field is required."]

        for factor in sorted(extra_factors):
            errors[factor] = ["Unexpected factor."]

        for factor in FACTOR_DEFINITIONS:
            if factor not in value:
                continue

            weight = value[factor]

            if type(weight) is not int:
                errors[factor] = ["A valid integer is required."]
            elif weight < WEIGHT_MIN:
                errors[factor] = [
                    f"Ensure this value is greater than or equal to {WEIGHT_MIN}."
                ]
            elif weight > WEIGHT_MAX:
                errors[factor] = [
                    f"Ensure this value is less than or equal to {WEIGHT_MAX}."
                ]

        if errors:
            raise serializers.ValidationError(errors)

        return {
            factor: value[factor]
            for factor in FACTOR_DEFINITIONS
        }
