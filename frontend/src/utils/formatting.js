const FR_DATE = new Intl.DateTimeFormat('fr-FR', {
  day: 'numeric',
  month: 'long',
  year: 'numeric',
})

export function formatDate(isoDate) {
  if (!isoDate) return 'Date inconnue'
  try {
    return FR_DATE.format(new Date(isoDate))
  } catch {
    return isoDate
  }
}

export function formatDaysRemaining(days) {
  if (days < 0) return 'Expiré'
  if (days === 0) return "Aujourd'hui"
  if (days === 1) return '1 jour restant'
  return `${days} jours restants`
}

export function formatDeadline(isoDate, daysRemaining) {
  return `${formatDate(isoDate)} · ${formatDaysRemaining(daysRemaining)}`
}

export function scoreLabel(score) {
  if (score >= 75) return 'Très pertinent'
  if (score >= 55) return 'À examiner'
  return 'Correspondance faible'
}

export function scoreSeverity(score) {
  if (score >= 75) return 'success'
  if (score >= 55) return 'warning'
  return 'neutral'
}

export function confidenceLabel(confidence) {
  if (confidence === 'high') return 'Confiance élevée'
  if (confidence === 'medium') return 'Confiance moyenne'
  return 'Confiance faible'
}

export function strengthLabel(strength) {
  if (strength === 'strong') return 'Fort'
  if (strength === 'medium') return 'Moyen'
  return 'Faible'
}
