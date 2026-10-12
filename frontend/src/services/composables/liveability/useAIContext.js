import { computed, unref } from 'vue'

/*
 * Builds the context sent from the frontend to the AI endpoint.
 *
 * The frontend remains the source of truth for:
 * - active year
 * - selected area
 * - comparison areas
 * - active factors
 * - preferences
 * - importance
 * - hard limits
 * - personalised scores/ranks
 * - Top 5 recommendations
 *
 * The AI should explain this state, not recalculate it.
 */

export function useAIContext({
  activeYear,
  selectedArea,
  compareAreaA,
  compareAreaB,
  activeFactors,
  preferences,
  priorities,
  appliedFilters,
  areaResults,
  recommendedLimit,
}) {
  /* HELPERS */

  function getAreaCode(area) {
    return String(
      area?.sa2_code ??
      area?.sa2Code ??
      area?.area_code ??
      area?.areaCode ??
      area?.code ??
      area?.properties?.sa2_code ??
      area?.properties?.sa2Code ??
      area?.properties?.area_code ??
      area?.properties?.asgs_code ??
      '',
    ).trim()
  }

  function getAreaName(area) {
    return (
      area?.name ??
      area?.area_name ??
      area?.areaName ??
      area?.properties?.name ??
      area?.properties?.area_name ??
      null
    )
  }

  function getAreaIdentity(area) {
    if (!area) {
      return ''
    }

    const code = getAreaCode(area)

    if (code) {
      return `code:${code}`
    }

    const name = getAreaName(area)

    if (name) {
      return `name:${String(name).trim().toLowerCase()}`
    }

    return ''
  }

  function getActiveFactorKeys() {
    const value = unref(activeFactors)

    if (!Array.isArray(value)) {
      return []
    }

    return [
      ...new Set(
        value.filter(
          (key) => typeof key === 'string' && key.trim(),
        ),
      ),
    ]
  }

  function isUsableNumber(value) {
    return (
      value !== null &&
      value !== undefined &&
      value !== '' &&
      Number.isFinite(Number(value))
    )
  }

  /* RESULT AREA */

  function getAIResultArea(area) {
    if (!area) {
      return null
    }

    const factorKeys = getActiveFactorKeys()

    const factorMatches = Object.fromEntries(
      factorKeys.map((factorKey) => [
        factorKey,
        area?.factor_matches?.[factorKey] ?? null,
      ]),
    )

    const noDataFactors = factorKeys.filter((factorKey) => {
      const value = area?.factor_matches?.[factorKey]
      return !isUsableNumber(value)
    })

    const rank = isUsableNumber(area?.rank)
      ? Number(area.rank)
      : null

    const score = isUsableNumber(area?.liveability_score)
      ? Number(area.liveability_score)
      : null

    return {
      area_code: getAreaCode(area),
      area_name:
        getAreaName(area) ?? 'Greater Melbourne area',
      liveability_score: score,
      rank,
      is_top_5: Boolean(area?.is_recommended),
      outside_preferred_range: Boolean(
        area?.is_filtered_out,
      ),
      factor_matches: factorMatches,
      no_data_factors: noDataFactors,
    }
  }

  /* TOP RECOMMENDED AREAS */

  const recommendedAreas = computed(() => {
    const results = unref(areaResults)

    if (!Array.isArray(results)) {
      return []
    }

    const configuredLimit = Number(
      unref(recommendedLimit),
    )

    const limit =
      Number.isFinite(configuredLimit) &&
        configuredLimit > 0
        ? configuredLimit
        : 5

    return results
      .filter(
        (area) =>
          area?.is_recommended === true &&
          isUsableNumber(area?.rank),
      )
      .sort(
        (a, b) =>
          Number(a.rank) - Number(b.rank),
      )
      .slice(0, limit)
  })

  /* AI CONTEXT */

  const aiContext = computed(() => {
    const currentSelectedArea = unref(selectedArea)

    const comparisonAreas = [
      unref(compareAreaA),
      unref(compareAreaB),
    ].filter(Boolean)

    /*
     * Include:
     * - selected area
     * - comparison areas
     * - application-calculated Top N areas
     *
     * This lets the AI answer questions such as
     * "show/explain my top recommended areas"
     * without recalculating rankings itself.
     */
    const relevantAreas = [
      currentSelectedArea,
      ...comparisonAreas,
      ...recommendedAreas.value,
    ].filter(Boolean)

    const uniqueAreaMap = new Map()

    for (const area of relevantAreas) {
      const identity = getAreaIdentity(area)

      if (!identity) {
        continue
      }

      if (!uniqueAreaMap.has(identity)) {
        uniqueAreaMap.set(identity, area)
      }
    }

    const filters = unref(appliedFilters)

    const hardLimits = Object.fromEntries(
      (Array.isArray(filters) ? filters : [])
        .filter(
          (filter) =>
            filter &&
            typeof filter === 'object' &&
            !Array.isArray(filter) &&
            typeof filter.key === 'string' &&
            filter.key,
        )
        .map((filter) => [
          filter.key,
          { ...filter },
        ]),
    )

    const preferenceState = unref(preferences)
    const importanceState = unref(priorities)

    return {
      year: Number(unref(activeYear)),

      selected_area: currentSelectedArea
        ? {
          code: getAreaCode(currentSelectedArea),
          name: getAreaName(currentSelectedArea),
        }
        : null,

      comparison_areas: comparisonAreas.map(
        (area) => ({
          code: getAreaCode(area),
          name: getAreaName(area),
        }),
      ),

      selected_factors: getActiveFactorKeys(),

      preferences:
        preferenceState &&
          typeof preferenceState === 'object' &&
          !Array.isArray(preferenceState)
          ? { ...preferenceState }
          : {},

      importance:
        importanceState &&
          typeof importanceState === 'object' &&
          !Array.isArray(importanceState)
          ? { ...importanceState }
          : {},

      hard_limits: hardLimits,

      results: {
        areas: Array.from(uniqueAreaMap.values())
          .map(getAIResultArea)
          .filter(Boolean),
      },
    }
  })

  return {
    aiContext,
    recommendedAreas,
    getAIResultArea,
    getAreaCode,
  }
}
