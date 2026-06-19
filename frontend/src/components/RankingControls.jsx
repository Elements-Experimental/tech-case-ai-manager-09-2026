import { Button, Slider } from '@heroui/react'
import { DEFAULT_WEIGHTS, normalizeWeights } from '../utils/ranking.js'

const DIMENSIONS = [
  { key: 'expertise_fit', label: 'Expertise métier' },
  { key: 'impact_alignment', label: 'Alignement impact' },
  { key: 'actionability', label: 'Actionabilité' },
  { key: 'urgency', label: 'Urgence' },
]

export default function RankingControls({ weights, onChange }) {
  const normalized = normalizeWeights(weights)

  function handleChange(key, value) {
    const updated = { ...weights, [key]: value }
    const total = Object.values(updated).reduce((s, v) => s + v, 0)
    if (total === 0) {
      onChange(DEFAULT_WEIGHTS)
    } else {
      onChange(updated)
    }
  }

  function restoreDefaults() {
    onChange(DEFAULT_WEIGHTS)
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-semibold text-gray-700">Pondération du score</h2>
        <Button size="sm" variant="ghost" onPress={restoreDefaults} className="text-xs text-gray-500 hover:text-gray-700">
          Défauts EA
        </Button>
      </div>

      <div className="space-y-4">
        {DIMENSIONS.map(dim => (
          <div key={dim.key}>
            <div className="flex justify-between items-center mb-1">
              <label className="text-xs text-gray-600">{dim.label}</label>
              <span className="text-xs font-semibold tabular-nums text-gray-700">
                {Math.round(normalized[dim.key] || 0)}%
              </span>
            </div>
            <Slider
              minValue={0}
              maxValue={100}
              step={5}
              value={weights[dim.key] ?? DEFAULT_WEIGHTS[dim.key]}
              onChange={(val) => handleChange(dim.key, val)}
              aria-label={`Poids ${dim.label}`}
              className="w-full"
            >
              <Slider.Track>
                <Slider.Fill />
                <Slider.Thumb />
              </Slider.Track>
            </Slider>
          </div>
        ))}
      </div>
    </div>
  )
}
