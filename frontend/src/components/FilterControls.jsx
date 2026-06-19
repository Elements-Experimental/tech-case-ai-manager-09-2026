import { Button } from '@heroui/react'
import { getActiveFilterCount } from '../utils/filtering.js'

const SCORE_OPTIONS = [
  { id: '55', label: 'Score ≥ 55 (défaut)' },
  { id: '65', label: 'Score ≥ 65' },
  { id: '75', label: 'Score ≥ 75' },
  { id: '0', label: 'Tous les scores' },
]

const CRITERION_OPTIONS = [
  { id: '', label: 'Tous les critères' },
  { id: 'social', label: 'Critère social' },
  { id: 'environnement', label: 'Critère environnemental' },
]

const CONTRACT_OPTIONS = [
  { id: '', label: 'Tous les types' },
  { id: 'Services', label: 'Services' },
  { id: 'Fournitures', label: 'Fournitures' },
  { id: 'Travaux', label: 'Travaux' },
]

const MAX_DAYS_OPTIONS = [
  { id: '0', label: 'Toutes les échéances' },
  { id: '30', label: '≤ 30 jours' },
  { id: '60', label: '≤ 60 jours' },
  { id: '90', label: '≤ 90 jours' },
]

function SimpleSelect({ label, value, onChange, options }) {
  return (
    <div>
      <label className="text-xs text-gray-600 block mb-1">{label}</label>
      <select
        value={value || ''}
        onChange={e => onChange(e.target.value)}
        className="w-full text-sm border border-gray-200 rounded-md px-2 py-1.5 bg-white text-gray-800 focus:outline-none focus:ring-2 focus:ring-blue-300"
      >
        {options.map(opt => (
          <option key={opt.id} value={opt.id}>{opt.label}</option>
        ))}
      </select>
    </div>
  )
}

export default function FilterControls({ filters, onChange, resultCount, totalCount }) {
  const activeCount = getActiveFilterCount(filters)

  function update(key, value) {
    onChange({ ...filters, [key]: value })
  }

  function resetAll() {
    onChange({ minScore: 55 })
  }

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-semibold text-gray-700">Filtres</h2>
        {activeCount > 0 && (
          <Button size="sm" variant="ghost" onPress={resetAll} className="text-xs text-gray-500">
            Réinitialiser ({activeCount})
          </Button>
        )}
      </div>

      <div>
        <label className="text-xs text-gray-600 block mb-1">Recherche</label>
        <input
          type="search"
          value={filters.search || ''}
          onChange={e => update('search', e.target.value)}
          placeholder="Titre, acheteur, descripteur…"
          aria-label="Rechercher des opportunités"
          className="w-full text-sm border border-gray-200 rounded-md px-3 py-1.5 bg-white text-gray-800 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-300"
        />
      </div>

      <SimpleSelect
        label="Score minimum"
        value={String(filters.minScore || 55)}
        onChange={v => update('minScore', Number(v))}
        options={SCORE_OPTIONS}
      />

      <div>
        <label className="text-xs text-gray-600 block mb-1">Domaine d'expertise</label>
        <input
          type="text"
          value={filters.expertiseArea || ''}
          onChange={e => update('expertiseArea', e.target.value)}
          placeholder="Ex. IA, données, accessibilité…"
          aria-label="Filtrer par domaine d'expertise"
          className="w-full text-sm border border-gray-200 rounded-md px-3 py-1.5 bg-white text-gray-800 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-300"
        />
      </div>

      <SimpleSelect
        label="Critère d'achat BOAMP"
        value={filters.criterion || ''}
        onChange={v => update('criterion', v)}
        options={CRITERION_OPTIONS}
      />

      <SimpleSelect
        label="Type de marché"
        value={filters.contractType || ''}
        onChange={v => update('contractType', v)}
        options={CONTRACT_OPTIONS}
      />

      <div>
        <label className="text-xs text-gray-600 block mb-1">Département</label>
        <input
          type="text"
          value={filters.department || ''}
          onChange={e => update('department', e.target.value)}
          placeholder="Ex. 75, 69…"
          aria-label="Filtrer par département"
          className="w-full text-sm border border-gray-200 rounded-md px-3 py-1.5 bg-white text-gray-800 placeholder-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-300"
        />
      </div>

      <SimpleSelect
        label="Délai maximal"
        value={String(filters.maxDays || 0)}
        onChange={v => update('maxDays', Number(v))}
        options={MAX_DAYS_OPTIONS}
      />

      <p className="text-xs text-gray-500 pt-1">
        <strong className="text-gray-700">{resultCount}</strong> résultat{resultCount !== 1 ? 's' : ''} sur {totalCount} candidat{totalCount !== 1 ? 's' : ''} évalué{totalCount !== 1 ? 's' : ''}
      </p>
    </div>
  )
}
