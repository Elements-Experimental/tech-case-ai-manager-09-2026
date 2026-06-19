const BASE = 'http://localhost:8000'

export async function fetchOpportunities({ publishedSince, candidateLimit } = {}) {
  const params = new URLSearchParams()
  if (publishedSince) params.set('published_since', publishedSince)
  if (candidateLimit) params.set('candidate_limit', String(candidateLimit))
  const qs = params.toString()
  const url = `${BASE}/api/opportunities${qs ? `?${qs}` : ''}`

  const res = await fetch(url)
  if (res.status === 504) throw new ApiError(504, 'BOAMP timeout — réessayez dans quelques instants.')
  if (res.status === 502) throw new ApiError(502, 'BOAMP indisponible — réessayez plus tard.')
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new ApiError(res.status, body.detail || `Erreur HTTP ${res.status}`)
  }
  return res.json()
}

export async function requestAIAnalysis(id) {
  const res = await fetch(`${BASE}/api/opportunities/${encodeURIComponent(id)}/ai-analysis`, {
    method: 'POST',
  })
  if (res.status === 404) throw new ApiError(404, 'Opportunité introuvable. Rafraîchissez les données.')
  if (res.status === 503) throw new ApiError(503, 'Analyse IA non disponible. Configurez OPENAI_API_KEY.')
  if (res.status === 504) throw new ApiError(504, 'Analyse IA timeout — réessayez.')
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new ApiError(res.status, body.detail || `Erreur HTTP ${res.status}`)
  }
  return res.json()
}

export class ApiError extends Error {
  constructor(status, message) {
    super(message)
    this.status = status
  }
}
