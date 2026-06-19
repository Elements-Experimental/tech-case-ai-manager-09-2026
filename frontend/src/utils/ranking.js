export const DEFAULT_WEIGHTS = {
  expertise_fit: 45,
  impact_alignment: 30,
  actionability: 20,
  urgency: 5,
}

export function normalizeWeights(weights) {
  const total = Object.values(weights).reduce((s, v) => s + v, 0)
  if (total === 0) return DEFAULT_WEIGHTS
  const factor = 100 / total
  return Object.fromEntries(Object.entries(weights).map(([k, v]) => [k, v * factor]))
}

export function calculateAdjustedScore(opp, weights) {
  const dims = opp.score_dimensions
  const norm = normalizeWeights(weights)
  const total = Object.values(norm).reduce((s, v) => s + v, 0)
  if (total === 0) return 0
  const weighted =
    dims.expertise_fit * norm.expertise_fit +
    dims.impact_alignment * norm.impact_alignment +
    dims.actionability * norm.actionability +
    dims.urgency * norm.urgency
  return Math.round(Math.max(0, Math.min(100, weighted / total)))
}
