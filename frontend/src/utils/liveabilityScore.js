export const LIVEABILITY_FACTORS = [
  'population',
  'housing',
  'environment',
  'green_space',
  'education',
  'healthcare',
  'transport',
]


export const DEFAULT_RESULT_BANDS = [
  {
    key: 'low',
    label: 'Lower fit',
    min: 0,
    max: 45,
  },
  {
    key: 'medium',
    label: 'Medium',
    min: 46,
    max: 75,
  },
  {
    key: 'high',
    label: 'High',
    min: 76,
    max: 100,
  },
]

export const HOUSING_BUDGET_TOLERANCE = 0.30


function isValidNumber(value) {
  return (
    value !== null &&
    value !== undefined &&
    value !== '' &&
    Number.isFinite(Number(value))
  )
}


function clamp(value, min, max) {
  return Math.min(
    max,
    Math.max(min, value),
  )
}


/* =========================================================
   FACTOR AVAILABILITY
========================================================= */

export function isFactorAvailable(
  area,
  factorKey,
) {
  const factor =
    area?.factors?.[factorKey]

  if (!factor) {
    return false
  }

  if (
    factor.availability
    && factor.availability !== 'available'
  ) {
    return false
  }

  return true
}


/* =========================================================
   CLOSEST MATCH

   Used by:
   population
   environment
   green_space
   education
   healthcare
   transport
========================================================= */

export function calculateClosestMatch(
  position,
  targetPosition,
) {
  if (
    !isValidNumber(position)
    || !isValidNumber(targetPosition)
  ) {
    return null
  }

  const numericPosition =
    Number(position)

  const numericTarget =
    Number(targetPosition)

  if (
    numericPosition < 0
    || numericPosition > 100
    || numericTarget < 0
    || numericTarget > 100
  ) {
    return null
  }

  const span =
    Math.max(
      numericTarget,
      100 - numericTarget,
    )

  if (span === 0) {
    return null
  }

  const match =
    100 * (
      1
      - Math.abs(
        numericPosition
        - numericTarget,
      ) / span
    )

  return clamp(
    match,
    0,
    100,
  )
}


/* =========================================================
   AT-MOST MATCH

   Used by housing.

   A value at or below budget receives 100.

   Once the value exceeds the budget, the match decreases
   linearly until it reaches 0 at 30% over budget.
========================================================= */

export function calculateAtMostMatch(
  rawValue,
  userValue,
  tolerance = HOUSING_BUDGET_TOLERANCE,
) {
  if (
    !isValidNumber(rawValue)
    || !isValidNumber(userValue)
    || !isValidNumber(tolerance)
  ) {
    return null
  }

  const value =
    Number(rawValue)

  const budget =
    Number(userValue)

  const numericTolerance =
    Number(tolerance)

  if (
    budget <= 0
    || numericTolerance <= 0
  ) {
    return null
  }

  if (value <= budget) {
    return 100
  }

  const over =
    (value - budget)
    / (budget * numericTolerance)

  return clamp(
    100 * (1 - over),
    0,
    100,
  )
}


/* =========================================================
   SINGLE FACTOR MATCH
========================================================= */

export function calculateFactorMatch(
  area,
  factorKey,
  preference,
) {
  const factor =
    area?.factors?.[factorKey]

  if (
    !factor
    || !preference
    || !isFactorAvailable(
      area,
      factorKey,
    )
  ) {
    return null
  }

  const matchType =
    preference.match_type

  if (matchType === 'at_most') {
    return calculateAtMostMatch(
      factor.value,
      preference.user_value,
      preference.tolerance
      ?? HOUSING_BUDGET_TOLERANCE,
    )
  }

  if (matchType === 'closest') {
    return calculateClosestMatch(
      factor.position,
      preference.target_position,
    )
  }

  return null
}


/* =========================================================
   PERSONALISED LIVEABILITY

   SUM(match × importance)
   -----------------------
      SUM(importance)

   Any selected factor with unavailable data makes the area
   ineligible.

   Importance 0 is treated as switched off.
========================================================= */

export function calculateLiveabilityScore(
  area,
  preferences,
  priorities,
  activeFactors = LIVEABILITY_FACTORS,
) {
  if (
    !Array.isArray(activeFactors)
    || activeFactors.length === 0
  ) {
    return null
  }

  let weightedTotal = 0
  let totalWeight = 0

  for (const factorKey of activeFactors) {
    const priority =
      priorities?.[factorKey]

    if (!isValidNumber(priority)) {
      return null
    }

    const numericPriority =
      Number(priority)

    /*
     * Weight 0 means switched off.
     */
    if (numericPriority === 0) {
      continue
    }

    if (
      numericPriority < 0
      || numericPriority > 5
    ) {
      return null
    }

    /*
     * Every selected/effective factor must exist.
     * We never average over the remaining factors.
     */
    if (
      !isFactorAvailable(
        area,
        factorKey,
      )
    ) {
      return null
    }

    const preference =
      preferences?.[factorKey]

    if (!preference) {
      return null
    }

    const match =
      calculateFactorMatch(
        area,
        factorKey,
        preference,
      )

    if (!isValidNumber(match)) {
      return null
    }

    weightedTotal +=
      Number(match)
      * numericPriority

    totalWeight +=
      numericPriority
  }

  if (totalWeight === 0) {
    return null
  }

  return (
    weightedTotal
    / totalWeight
  )
}


/* =========================================================
   RESULT CATEGORY
========================================================= */

export function getScoreCategory(
  score,
  resultBands = DEFAULT_RESULT_BANDS,
) {
  if (!isValidNumber(score)) {
    return {
      key: 'no_data',
      label: 'No Data',
    }
  }

  const numericScore = Number(score)

  const category =
    resultBands.find(
      (item) =>
        numericScore >= Number(item.min)
        && numericScore <= Number(item.max),
    )

  return (
    category ?? {
      key: 'no_data',
      label: 'No Data',
    }
  )
}


/* =========================================================
   HARD FILTER HELPERS
========================================================= */

function getFilterSourceValue(
  area,
  filter,
) {
  const source =
    filter?.source

  if (!source) {
    return null
  }

  if (source.type === 'area') {
    return area?.[source.field]
  }

  if (source.type === 'factor') {
    const factor =
      area?.factors?.[source.factor]

    if (
      !factor
      || (
        factor.availability
        && factor.availability
        !== 'available'
      )
    ) {
      return null
    }

    return factor?.[source.field]
  }

  return null
}


function compareFilterValue(
  actualValue,
  expectedValue,
  operator,
) {
  if (
    !isValidNumber(actualValue)
    || !isValidNumber(expectedValue)
  ) {
    return false
  }

  const actual =
    Number(actualValue)

  const expected =
    Number(expectedValue)

  switch (operator) {
    case 'lte':
      return actual <= expected

    case 'lt':
      return actual < expected

    case 'gte':
      return actual >= expected

    case 'gt':
      return actual > expected

    case 'eq':
      return actual === expected

    default:
      return false
  }
}


/* =========================================================
   HARD FILTER

   Expected active filter shape:

   {
     key: 'max_weekly_rent',
     operator: 'lte',

     source: {
       type: 'factor',
       factor: 'housing',
       field: 'value'
     },

     value: 650
   }
========================================================= */

export function areaPassesHardFilters(
  area,
  activeFilters = [],
) {
  if (
    !Array.isArray(activeFilters)
    || activeFilters.length === 0
  ) {
    return true
  }

  for (const filter of activeFilters) {
    if (
      !filter
      || !isValidNumber(filter.value)
    ) {
      continue
    }

    const actualValue =
      getFilterSourceValue(
        area,
        filter,
      )

    /*
     * A hard constraint cannot be verified when
     * its value is unavailable, so the area fails.
     */
    if (!isValidNumber(actualValue)) {
      return false
    }

    if (
      !compareFilterValue(
        actualValue,
        filter.value,
        filter.operator,
      )
    ) {
      return false
    }
  }

  return true
}


export function applyHardFilters(
  areas,
  activeFilters = [],
) {
  if (!Array.isArray(areas)) {
    return []
  }

  return areas.filter(
    (area) =>
      areaPassesHardFilters(
        area,
        activeFilters,
      ),
  )
}


/* =========================================================
   APPLY PERSONALISED LIVEABILITY

   Output deliberately retains:
   liveability_score
   category
   rank
   is_recommended

   so the existing map / Top 5 / selected-area components can
   be migrated incrementally.
========================================================= */

export function applyLiveabilityScores(
  areas,
  preferences,
  priorities,
  activeFactors = LIVEABILITY_FACTORS,
  resultBands = DEFAULT_RESULT_BANDS,
) {
  if (!Array.isArray(areas)) {
    return []
  }

  return areas.map((area) => {
    const factorMatches = {}

    for (const factorKey of activeFactors) {
      const priority =
        Number(
          priorities?.[factorKey],
        )

      if (priority === 0) {
        continue
      }

      factorMatches[factorKey] =
        calculateFactorMatch(
          area,
          factorKey,
          preferences?.[factorKey],
        )
    }

    const liveabilityScore =
      calculateLiveabilityScore(
        area,
        preferences,
        priorities,
        activeFactors,
      )

    const roundedScore =
      isValidNumber(
        liveabilityScore,
      )
        ? Math.round(
          Number(liveabilityScore),
        )
        : null

    const category =
      getScoreCategory(
        roundedScore,
        resultBands,
      )

    return {
      ...area,

      preferences: {
        ...preferences,
      },

      priorities: {
        ...priorities,
      },

      active_factors: [
        ...activeFactors,
      ],

      factor_matches:
        factorMatches,

      /*
       * Temporary compatibility alias.
       *
       * Existing components that still expect
       * factor_scores can continue rendering while
       * they are migrated to factor_matches.
       */
      factor_scores:
        factorMatches,

      liveability_score:
        roundedScore,

      category:
        category.key,

      category_label:
        category.label,

      has_data:
        roundedScore !== null,

      rank:
        null,

      is_recommended:
        false,
    }
  })
}


/* =========================================================
   RANKING
========================================================= */

export function rankLiveabilityAreas(
  areas,
) {
  if (!Array.isArray(areas)) {
    return []
  }

  const eligibleAreas =
    areas.filter(
      (area) =>
        isValidNumber(
          area.liveability_score,
        )
        && isValidNumber(
          area.km_from_cbd,
        ),
    )

  return [
    ...eligibleAreas,
  ]
    .sort((a, b) => {
      const scoreDifference =
        Number(
          b.liveability_score,
        )
        - Number(
          a.liveability_score,
        )

      if (scoreDifference !== 0) {
        return scoreDifference
      }

      return (
        Number(a.km_from_cbd)
        - Number(b.km_from_cbd)
      )
    })
    .map(
      (area, index) => ({
        ...area,
        rank: index + 1,
      }),
    )
}


/* =========================================================
   TOP RECOMMENDATIONS
========================================================= */

export function getTopRecommendedAreas(
  areas,
  limit = 5,
) {
  return rankLiveabilityAreas(
    areas,
  )
    .slice(
      0,
      limit,
    )
    .map((area) => ({
      ...area,
      is_recommended: true,
    }))
}


export function applyRecommendedRanking(
  areas,
  limit = 5,
) {
  const rankedAreas =
    rankLiveabilityAreas(
      areas,
    )

  const rankingByCode =
    new Map(
      rankedAreas.map(
        (area) => [
          String(
            area.sa2_code,
          ),

          {
            rank:
              area.rank,

            isRecommended:
              area.rank <= limit,
          },
        ],
      ),
    )

  return areas.map(
    (area) => {
      const ranking =
        rankingByCode.get(
          String(
            area.sa2_code,
          ),
        )

      return {
        ...area,

        rank:
          ranking?.rank
          ?? null,

        is_recommended:
          ranking?.isRecommended
          ?? false,
      }
    },
  )
}
