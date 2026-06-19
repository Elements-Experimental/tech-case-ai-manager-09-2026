import { Chip } from '@heroui/react'
import { confidenceLabel } from '../utils/formatting.js'

const DIMENSIONS = [
  { key: 'expertise_fit', label: 'Expertise métier', weight: '45%' },
  { key: 'impact_alignment', label: 'Alignement impact', weight: '30%' },
  { key: 'actionability', label: 'Actionabilité', weight: '20%' },
  { key: 'urgency', label: 'Urgence', weight: '5%' },
]

function ScoreBar({ value }) {
  const pct = Math.max(0, Math.min(100, value))
  const color = pct >= 70 ? 'bg-green-500' : pct >= 45 ? 'bg-yellow-500' : 'bg-red-400'
  return (
    <div className="flex items-center gap-2 min-w-0">
      <div className="flex-1 bg-gray-100 rounded-full h-2 overflow-hidden">
        <div className={`${color} h-2 rounded-full transition-all duration-300`} style={{ width: `${pct}%` }} />
      </div>
      <span className="text-sm font-semibold tabular-nums w-7 text-right text-gray-700">{value}</span>
    </div>
  )
}

export default function ScoreBreakdown({ score_dimensions, impact_confidence, score_reasons, score_penalties, concerns, missing_information }) {
  const reasons = score_reasons || []
  const penalties = score_penalties || []
  const allReasons = reasons.filter(r => r.strength !== 'weak').slice(0, 6)
  const allPenalties = penalties.filter(p => p.strength !== 'weak').slice(0, 4)

  return (
    <div className="space-y-4">
      <h3 className="font-semibold text-gray-800 text-sm uppercase tracking-wide">Scores détaillés</h3>

      <div className="space-y-3">
        {DIMENSIONS.map(dim => (
          <div key={dim.key} className="grid grid-cols-[1fr_2fr] gap-3 items-center">
            <div>
              <div className="text-sm font-medium text-gray-700">{dim.label}</div>
              <div className="text-xs text-gray-400">Poids {dim.weight}</div>
            </div>
            <ScoreBar value={score_dimensions?.[dim.key] ?? 0} />
          </div>
        ))}
      </div>

      {allReasons.length > 0 && (
        <div>
          <div className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">Points positifs</div>
          <ul className="space-y-1">
            {allReasons.map((r, i) => (
              <li key={i} className="flex items-start gap-2 text-sm text-gray-700">
                <span className="text-green-500 mt-0.5">✓</span>
                {r.label}
              </li>
            ))}
          </ul>
        </div>
      )}

      {allPenalties.length > 0 && (
        <div>
          <div className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">Pénalités</div>
          <ul className="space-y-1">
            {allPenalties.map((p, i) => (
              <li key={i} className="flex items-start gap-2 text-sm text-orange-700">
                <span className="mt-0.5">⚠</span>
                {p.label}
              </li>
            ))}
          </ul>
        </div>
      )}

      {concerns && concerns.length > 0 && (
        <div>
          <div className="text-xs font-semibold text-red-500 uppercase tracking-wide mb-2">Points de vigilance</div>
          <ul className="space-y-1">
            {concerns.map((c, i) => (
              <li key={i} className="flex items-start gap-2 text-sm text-red-700">
                <span className="mt-0.5">!</span>
                {c}
              </li>
            ))}
          </ul>
        </div>
      )}

      {missing_information && missing_information.length > 0 && (
        <div>
          <div className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-2">Informations manquantes</div>
          <ul className="space-y-1">
            {missing_information.map((m, i) => (
              <li key={i} className="text-sm text-gray-500 italic">— {m}</li>
            ))}
          </ul>
        </div>
      )}

      {impact_confidence && (
        <div className="flex items-center gap-2 pt-1">
          <span className="text-xs text-gray-500">Confiance impact :</span>
          <Chip
            size="sm"
            variant="flat"
            className={
              impact_confidence === 'high' ? 'bg-green-100 text-green-800' :
              impact_confidence === 'medium' ? 'bg-yellow-100 text-yellow-800' :
              'bg-gray-100 text-gray-600'
            }
          >
            {confidenceLabel(impact_confidence)}
          </Chip>
        </div>
      )}
    </div>
  )
}
