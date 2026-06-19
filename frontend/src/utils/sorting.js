export const SORT_OPTIONS = [
  { id: 'score', label: 'Pertinence' },
  { id: 'date', label: 'Date de publication' },
  { id: 'deadline', label: 'Échéance' },
]

export function sortOpportunities(opportunities, sortBy) {
  return [...opportunities].sort((a, b) => {
    if (sortBy === 'date') {
      return new Date(b.publication_date) - new Date(a.publication_date)
    }
    if (sortBy === 'deadline') {
      return a.days_remaining - b.days_remaining
    }
    // Default: score desc, then deadline asc, then date desc
    if (b.adjustedScore !== a.adjustedScore) return b.adjustedScore - a.adjustedScore
    if (a.days_remaining !== b.days_remaining) return a.days_remaining - b.days_remaining
    return new Date(b.publication_date) - new Date(a.publication_date)
  })
}
