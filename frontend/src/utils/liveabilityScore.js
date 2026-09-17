export const LIVEABILITY_FACTORS = [
  'population',
  'housing',
  'climate',
  'healthcare',
  'schools',
  'green_space',
]

export const SCORE_CATEGORIES = [
  {
    key: 'low',
    label: 'Low',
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

function isValidNumber(value) {
  return (
    value !== null &&
    value !== undefined &&
    value !== '' &&
    Number.isFinite(Number(value))
  )
}

export function calculateLiveabilityScore(factorScores, priorities, activeFactors = LIVEABILITY_FACTORS,) {
  if (!Array.isArray(activeFactors) || activeFactors.length === 0) {
    return null
  }

  let weightedScore = 0
  let totalPriority = 0

  for (const factor of activeFactors) {
    const factorScore = factorScores?.[factor]

    const priority = priorities?.[factor]

    if (!isValidNumber(factorScore) || !isValidNumber(priority)) {
      return null
    }

    const numericScore = Number(factorScore)

    const numericPriority = Number(priority)

    if (numericPriority < 1 || numericPriority > 5) {
      return null
    }

    weightedScore += numericScore * numericPriority
    totalPriority += numericPriority
  }

  if (totalPriority === 0) {
    return null
  }

  return Math.round(weightedScore / totalPriority,)
}

export function getScoreCategory(score) {
  if (!isValidNumber(score)) {
    return {
      key: 'no_data',
      label: 'No Data',
    }
  }

  const numericScore = Number(score)

  const category = SCORE_CATEGORIES.find((item) =>
    numericScore >= item.min &&
    numericScore <= item.max,
  )

  return (
    category ?? {
      key: 'no_data',
      label: 'No Data',
    }
  )
}

export function applyLiveabilityScores(areas, priorities, activeFactors = LIVEABILITY_FACTORS,) {
  return areas.map((area) => {
    const liveabilityScore = calculateLiveabilityScore(area.factor_scores, priorities, activeFactors,)

    const category = getScoreCategory(liveabilityScore,)

    return {
      ...area,

      priorities: {
        ...priorities,
      },

      active_factors: [
        ...activeFactors,
      ],

      liveability_score: liveabilityScore,
      category: category.key,
      category_label: category.label,
      has_data: liveabilityScore !== null,
      rank: null,
      is_recommended: false,
    }
  })
}

export function rankLiveabilityAreas(areas,) {
  const eligibleAreas =
    areas.filter(
      (area) =>
        isValidNumber(
          area.liveability_score,
        ) &&
        isValidNumber(
          area.km_from_cbd,
        ),
    )

  const rankedAreas = [
    ...eligibleAreas,
  ].sort((a, b) => {

    const scoreDifference = Number(b.liveability_score,) - Number(a.liveability_score,)

    if (scoreDifference !== 0) {
      return scoreDifference
    }

    return (Number(a.km_from_cbd) - Number(b.km_from_cbd))
  })

  return rankedAreas.map(
    (area, index) => ({
      ...area,
      rank: index + 1,
    }),
  )
}

export function getTopRecommendedAreas(areas, limit = 5,) {
  return rankLiveabilityAreas(areas,)
    .slice(0, limit)
    .map((area) => ({
      ...area,
      is_recommended: true,
    }))
}

export function applyRecommendedRanking(areas, limit = 5,) {
  const rankedAreas = rankLiveabilityAreas(areas,)

  const rankingByCode = new Map(
    rankedAreas.map((area) => [
      String(area.sa2_code),

      {
        rank: area.rank,
        isRecommended: area.rank <= limit,
      },
    ]),
  )

  return areas.map((area) => {
    const ranking = rankingByCode.get(String(area.sa2_code),)

    return {
      ...area,
      rank: ranking?.rank ?? null,
      is_recommended: ranking?.isRecommended ?? false,
    }
  })
}
