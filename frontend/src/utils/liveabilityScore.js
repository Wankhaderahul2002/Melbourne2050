export function calculateLiveabilityScore(factorScores, weights) {
  const populationScore = Number(
    factorScores?.population ?? 0,
  )

  const housingScore = Number(
    factorScores?.housing ?? 0,
  )

  const climateScore = Number(
    factorScores?.climate ?? 0,
  )

  const populationWeight = Number(
    weights?.population ?? 0,
  )

  const housingWeight = Number(
    weights?.housing ?? 0,
  )

  const climateWeight = Number(
    weights?.climate ?? 0,
  )

  const totalWeight =
    populationWeight +
    housingWeight +
    climateWeight

  if (totalWeight === 0) {
    return 0
  }

  const weightedScore =
    populationScore * populationWeight +
    housingScore * housingWeight +
    climateScore * climateWeight

  return Math.round(
    weightedScore / totalWeight,
  )
}

export function applyLiveabilityScores(
  areas,
  weights,
) {
  return areas.map((area) => ({
    ...area,

    weights: {
      ...weights,
    },

    liveability_score:
      calculateLiveabilityScore(
        area.factor_scores,
        weights,
      ),
  }))
}
