import { useCallback, useEffect, useMemo, useState } from 'react'
import { Button, Chip, Spinner } from '@heroui/react'
import { fetchOpportunities, requestAIAnalysis } from './api.js'
import { DEFAULT_WEIGHTS, calculateAdjustedScore } from './utils/ranking.js'
import { filterOpportunities } from './utils/filtering.js'
import { sortOpportunities, SORT_OPTIONS } from './utils/sorting.js'
import { formatDate } from './utils/formatting.js'
import FilterControls from './components/FilterControls.jsx'
import RankingControls from './components/RankingControls.jsx'
import OpportunityList from './components/OpportunityList.jsx'
import OpportunityDetails from './components/OpportunityDetails.jsx'

const INITIAL_FILTERS = { minScore: 55 }

export default function App() {
  const [candidates, setCandidates] = useState([])
  const [meta, setMeta] = useState(null)
  const [loadingState, setLoadingState] = useState('idle')
  const [error, setError] = useState(null)
  const [filters, setFilters] = useState(INITIAL_FILTERS)
  const [weights, setWeights] = useState(DEFAULT_WEIGHTS)
  const [sortBy, setSortBy] = useState('score')
  const [selectedId, setSelectedId] = useState(null)
  const [aiAnalyses, setAiAnalyses] = useState({})
  const [aiLoading, setAiLoading] = useState(false)
  const [aiError, setAiError] = useState(null)

  const load = useCallback(async (isRefresh = false) => {
    setLoadingState(prev => {
      if (prev === 'loading' || prev === 'refreshing') return prev
      return isRefresh ? 'refreshing' : 'loading'
    })
    setError(null)
    try {
      const data = await fetchOpportunities()
      setCandidates(data.opportunities || [])
      setMeta({
        candidate_count: data.candidate_count,
        returned_count: data.returned_count,
        retrieved_at: data.retrieved_at,
        upstream_warning: data.upstream_warning,
      })
      setLoadingState('success')
    } catch (err) {
      setError(err.message)
      setLoadingState(prev => isRefresh && prev !== 'loading' ? 'success' : 'error')
    }
  }, [])

  // eslint-disable-next-line react-hooks/set-state-in-effect
  useEffect(() => { load(false) }, [load])

  const opportunities = useMemo(() => (
    candidates.map(opp => ({
      ...opp,
      adjustedScore: calculateAdjustedScore(opp, weights),
    }))
  ), [candidates, weights])

  const filteredAndSorted = useMemo(() => (
    sortOpportunities(filterOpportunities(opportunities, filters), sortBy)
  ), [opportunities, filters, sortBy])

  const selectedOpp = useMemo(() => (
    selectedId ? opportunities.find(o => o.id === selectedId) : null
  ), [opportunities, selectedId])

  async function handleAIAnalysis() {
    if (!selectedId || aiLoading) return
    setAiLoading(true)
    setAiError(null)
    try {
      const analysis = await requestAIAnalysis(selectedId)
      setAiAnalyses(prev => ({ ...prev, [selectedId]: analysis }))
    } catch (err) {
      setAiError(err.message)
    } finally {
      setAiLoading(false)
    }
  }

  function openDetails(id) {
    setSelectedId(id)
    setAiError(null)
  }

  function closeDetails() {
    setSelectedId(null)
    setAiError(null)
  }

  const isRefreshing = loadingState === 'refreshing'

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-40">
        <div className="max-w-7xl mx-auto px-4 py-3 flex items-center justify-between gap-4">
          <div className="min-w-0">
            <h1 className="font-semibold text-gray-900 text-base truncate">
              Détecteur d'Opportunités BOAMP
            </h1>
            <p className="text-xs text-gray-500 truncate">
              Elements Accelerate — appels d'offres publics
            </p>
          </div>
          <div className="flex items-center gap-3 shrink-0">
            {meta?.retrieved_at && (
              <span className="text-xs text-gray-400 hidden sm:block">
                Mis à jour {formatDate(meta.retrieved_at)}
              </span>
            )}
            {meta?.upstream_warning && (
              <Chip size="sm" variant="flat" className="bg-yellow-100 text-yellow-800 text-xs">
                Avertissement
              </Chip>
            )}
            <Button
              size="sm"
              variant="flat"
              onPress={() => load(true)}
              isDisabled={isRefreshing || loadingState === 'loading'}
              aria-label="Rafraîchir les données BOAMP"
            >
              {isRefreshing ? <Spinner size="sm" /> : 'Rafraîchir'}
            </Button>
          </div>
        </div>
      </header>

      {/* Refresh warning banner */}
      {loadingState === 'success' && error && (
        <div role="alert" className="bg-yellow-50 border-b border-yellow-200 px-4 py-2 text-xs text-yellow-800 text-center">
          Rafraîchissement échoué — données précédentes affichées. {error}
        </div>
      )}

      <div className="max-w-7xl mx-auto px-4 py-6">
        <div className="flex flex-col md:flex-row gap-6">

          {/* Sidebar */}
          <aside className="w-full md:w-72 shrink-0 space-y-6" aria-label="Contrôles">
            <div className="bg-white rounded-xl border border-gray-200 p-4 space-y-1">
              <FilterControls
                filters={filters}
                onChange={setFilters}
                resultCount={filteredAndSorted.length}
                totalCount={meta?.candidate_count ?? 0}
              />
            </div>
            <div className="bg-white rounded-xl border border-gray-200 p-4">
              <RankingControls weights={weights} onChange={setWeights} />
            </div>
          </aside>

          {/* Main */}
          <main className="flex-1 min-w-0 space-y-4" aria-label="Opportunités">
            {/* Sort bar */}
            <div className="flex items-center gap-2 flex-wrap">
              <span className="text-xs text-gray-500">Tri :</span>
              {SORT_OPTIONS.map(opt => (
                <button
                  key={opt.id}
                  onClick={() => setSortBy(opt.id)}
                  className={`text-xs px-3 py-1 rounded-full border transition-colors ${
                    sortBy === opt.id
                      ? 'bg-blue-600 text-white border-blue-600'
                      : 'bg-white text-gray-600 border-gray-200 hover:border-gray-400'
                  }`}
                  aria-pressed={sortBy === opt.id}
                >
                  {opt.label}
                </button>
              ))}
              {meta && (
                <span className="text-xs text-gray-400 ml-auto">
                  {filteredAndSorted.length} résultat{filteredAndSorted.length !== 1 ? 's' : ''}
                </span>
              )}
            </div>

            <OpportunityList
              opportunities={filteredAndSorted}
              loadingState={loadingState}
              error={error}
              onSelect={openDetails}
              onRefresh={() => load(true)}
            />
          </main>
        </div>
      </div>

      {/* Opportunity details drawer */}
      <OpportunityDetails
        opportunity={selectedOpp}
        isOpen={!!selectedId}
        onClose={closeDetails}
        onAIAnalysis={handleAIAnalysis}
        aiAnalysis={selectedId ? aiAnalyses[selectedId] : null}
        aiLoading={aiLoading}
        aiError={aiError}
      />
    </div>
  )
}
