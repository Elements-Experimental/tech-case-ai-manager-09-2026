import { Button, Spinner } from '@heroui/react'
import OpportunityCard from './OpportunityCard.jsx'

export default function OpportunityList({ opportunities, loadingState, error, onSelect, onRefresh }) {
  if (loadingState === 'loading') {
    return (
      <div className="flex flex-col items-center justify-center py-16 gap-4" role="status" aria-live="polite">
        <Spinner size="lg" />
        <p className="text-gray-500 text-sm">Chargement des opportunités BOAMP…</p>
      </div>
    )
  }

  if (loadingState === 'error' && !opportunities?.length) {
    return (
      <div className="flex flex-col items-center justify-center py-16 gap-4" role="alert">
        <div className="text-center">
          <p className="text-gray-800 font-medium mb-1">Impossible de charger les données BOAMP</p>
          <p className="text-gray-500 text-sm mb-4">{error}</p>
          <Button onPress={onRefresh} variant="flat">
            Réessayer
          </Button>
        </div>
      </div>
    )
  }

  if (!opportunities || opportunities.length === 0) {
    const isFiltered = loadingState === 'success'
    return (
      <div className="flex flex-col items-center justify-center py-16 gap-3 text-center" role="status">
        <div className="text-3xl text-gray-300">📋</div>
        <p className="text-gray-600 font-medium">
          {isFiltered
            ? 'Aucun résultat pour ces filtres'
            : 'Aucun appel d\'offres pertinent (score ≥ 55) actuellement'
          }
        </p>
        <p className="text-gray-400 text-sm">
          {isFiltered
            ? 'Essayez d\'élargir vos critères ou de réinitialiser les filtres.'
            : 'Rafraîchissez pour récupérer les dernières publications BOAMP.'
          }
        </p>
        {!isFiltered && (
          <Button onPress={onRefresh} variant="flat" size="sm">
            Rafraîchir
          </Button>
        )}
      </div>
    )
  }

  return (
    <div role="list" className="space-y-3">
      {opportunities.map(opp => (
        <div key={opp.id} role="listitem">
          <OpportunityCard
            opportunity={opp}
            onOpen={() => onSelect(opp.id)}
          />
        </div>
      ))}
    </div>
  )
}
