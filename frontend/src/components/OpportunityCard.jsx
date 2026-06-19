import { Button, Card, Chip } from '@heroui/react'
import { formatDate, formatDaysRemaining, scoreLabel, scoreSeverity } from '../utils/formatting.js'

function ScoreBadge({ score }) {
  const sev = scoreSeverity(score)
  const bg = sev === 'success' ? 'bg-green-50 border border-green-200' :
             sev === 'warning' ? 'bg-yellow-50 border border-yellow-200' :
             'bg-gray-50 border border-gray-200'
  const text = sev === 'success' ? 'text-green-800' :
               sev === 'warning' ? 'text-yellow-800' :
               'text-gray-600'
  return (
    <div className={`flex flex-col items-center justify-center rounded-lg px-3 py-2 ${bg} min-w-[4rem]`} aria-label={`Score : ${score} — ${scoreLabel(score)}`}>
      <span className={`text-2xl font-bold tabular-nums leading-none ${text}`}>{score}</span>
      <span className={`text-xs font-medium mt-0.5 text-center leading-tight ${text}`}>{scoreLabel(score)}</span>
    </div>
  )
}

export default function OpportunityCard({ opportunity: opp, onOpen }) {
  const topReasons = (opp.score_reasons || [])
    .filter(r => r.strength === 'strong' || r.strength === 'medium')
    .slice(0, 3)

  return (
    <Card className="w-full hover:shadow-md transition-shadow duration-200">
      <Card.Content className="p-4">
        <div className="flex gap-4">
          <ScoreBadge score={opp.adjustedScore} />

          <div className="flex-1 min-w-0 space-y-2">
            <div>
              <h2 className="font-semibold text-gray-900 text-sm leading-snug line-clamp-2">
                {opp.title}
              </h2>
              <p className="text-xs text-gray-500 mt-0.5">
                {opp.buyer}
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2 text-xs text-gray-600">
              <span>
                Échéance : <strong>{formatDate(opp.submission_deadline)}</strong>
              </span>
              <span className={`font-medium ${opp.days_remaining <= 14 ? 'text-orange-600' : 'text-gray-500'}`}>
                · {formatDaysRemaining(opp.days_remaining)}
              </span>
            </div>

            <div className="flex flex-wrap gap-1">
              {opp.contract_type && (
                <Chip size="sm" variant="flat" className="bg-blue-50 text-blue-700 text-xs">
                  {opp.contract_type}
                </Chip>
              )}
              {(opp.departments || []).slice(0, 2).map(d => (
                <Chip key={d} size="sm" variant="flat" className="bg-gray-100 text-gray-600 text-xs">
                  Dép. {d}
                </Chip>
              ))}
              {(opp.procurement_criteria || []).slice(0, 2).map(c => (
                <Chip key={c} size="sm" variant="flat" className="bg-green-50 text-green-700 text-xs">
                  {c}
                </Chip>
              ))}
            </div>

            {topReasons.length > 0 && (
              <ul className="space-y-0.5">
                {topReasons.map((r, i) => (
                  <li key={i} className="flex items-start gap-1.5 text-xs text-gray-600">
                    <span className="text-green-500 mt-px shrink-0">✓</span>
                    <span className="line-clamp-1">{r.label}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        </div>

        <div className="mt-3 flex justify-end">
          <Button
            size="sm"
            variant="flat"
            onPress={onOpen}
            aria-label={`Voir les détails : ${opp.title}`}
          >
            Voir les détails
          </Button>
        </div>
      </Card.Content>
    </Card>
  )
}
