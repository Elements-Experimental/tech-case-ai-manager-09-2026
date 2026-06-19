import { Button, Chip, Spinner } from '@heroui/react'
import { Drawer } from '@heroui/react'
import { formatDate, formatDeadline, confidenceLabel } from '../utils/formatting.js'
import ScoreBreakdown from './ScoreBreakdown.jsx'

const DISCLAIMER = 'Estimation préliminaire — non évalué par Elements Impact'

function Section({ title, children }) {
  return (
    <div className="py-4 border-b border-gray-100 last:border-0">
      <h3 className="text-xs font-semibold uppercase tracking-wide text-gray-500 mb-2">{title}</h3>
      {children}
    </div>
  )
}

function Value({ value, fallback = 'Non renseigné' }) {
  if (value === null || value === undefined || value === '') return <span className="text-gray-400 italic">{fallback}</span>
  return <span className="text-gray-800">{value}</span>
}

function BoolValue({ value }) {
  if (value === null || value === undefined) return <span className="text-gray-400 italic">Non renseigné</span>
  return <span className={value ? 'text-green-700' : 'text-gray-600'}>{value ? 'Oui' : 'Non'}</span>
}

export default function OpportunityDetails({ opportunity: opp, isOpen, onClose, onAIAnalysis, aiAnalysis, aiLoading, aiError }) {
  if (!opp) return null

  return (
    <Drawer state={{ isOpen, setOpen: (v) => !v && onClose(), open: () => {}, close: onClose, toggle: () => {} }}>
      <Drawer.Backdrop isDismissable />
      <Drawer.Content placement="right" className="w-full max-w-2xl">
        <Drawer.Dialog>
          <Drawer.Header className="flex items-start justify-between gap-4 p-4 border-b border-gray-200">
            <div className="flex-1 min-w-0">
              <Drawer.Heading className="font-semibold text-gray-900 text-base leading-snug pr-8">
                {opp.title}
              </Drawer.Heading>
              <p className="text-sm text-gray-500 mt-1">{opp.buyer}</p>
            </div>
            <Drawer.CloseTrigger className="shrink-0" />
          </Drawer.Header>

          <Drawer.Body className="p-4 overflow-y-auto space-y-0">

            <Section title="Informations générales">
              <dl className="grid grid-cols-2 gap-x-4 gap-y-2 text-sm">
                <div>
                  <dt className="text-gray-500">Lieu</dt>
                  <dd><Value value={opp.location} /></dd>
                </div>
                <div>
                  <dt className="text-gray-500">Publiée le</dt>
                  <dd><Value value={formatDate(opp.publication_date)} /></dd>
                </div>
                <div className="col-span-2">
                  <dt className="text-gray-500">Échéance de réponse</dt>
                  <dd className="font-medium text-gray-800">{formatDeadline(opp.submission_deadline, opp.days_remaining)}</dd>
                </div>
                <div>
                  <dt className="text-gray-500">Procédure</dt>
                  <dd><Value value={opp.procedure_type} /></dd>
                </div>
                <div>
                  <dt className="text-gray-500">Type de marché</dt>
                  <dd><Value value={opp.contract_type} /></dd>
                </div>
                <div>
                  <dt className="text-gray-500">Durée</dt>
                  <dd><Value value={opp.duration} /></dd>
                </div>
                <div>
                  <dt className="text-gray-500">Valeur estimée</dt>
                  <dd><Value value={opp.estimated_value} /></dd>
                </div>
                <div>
                  <dt className="text-gray-500">PME adaptée</dt>
                  <dd><BoolValue value={opp.sme_suitable} /></dd>
                </div>
                <div>
                  <dt className="text-gray-500">Financement UE</dt>
                  <dd><BoolValue value={opp.eu_funded} /></dd>
                </div>
              </dl>
              <div className="mt-2 flex flex-wrap gap-1">
                {(opp.departments || []).map(d => (
                  <Chip key={d} size="sm" variant="flat" className="bg-gray-100 text-gray-600 text-xs">Dép. {d}</Chip>
                ))}
              </div>
            </Section>

            <Section title="Description">
              {opp.description
                ? <p className="text-sm text-gray-700 whitespace-pre-wrap leading-relaxed">{opp.description}</p>
                : <span className="text-gray-400 italic text-sm">Non renseigné</span>
              }
            </Section>

            {opp.descriptors?.length > 0 && (
              <Section title="Descripteurs & codes CPV">
                <div className="flex flex-wrap gap-1 mb-2">
                  {opp.descriptors.map(d => (
                    <Chip key={d} size="sm" variant="flat" className="bg-blue-50 text-blue-700 text-xs">{d}</Chip>
                  ))}
                </div>
                {opp.cpv_codes?.length > 0 && (
                  <div className="flex flex-wrap gap-1">
                    {opp.cpv_codes.map(c => (
                      <Chip key={c} size="sm" variant="flat" className="bg-gray-100 text-gray-600 text-xs font-mono">{c}</Chip>
                    ))}
                  </div>
                )}
              </Section>
            )}

            {opp.lots?.length > 0 && (
              <Section title={`Lots (${opp.lots.length})`}>
                <div className="space-y-2">
                  {opp.lots.map(lot => (
                    <div key={lot.id} className="text-sm border border-gray-100 rounded p-2">
                      <div className="font-medium text-gray-800">Lot {lot.id} — {lot.title}</div>
                      {lot.description && <p className="text-gray-600 text-xs mt-0.5">{lot.description}</p>}
                      {lot.estimated_value && <p className="text-gray-500 text-xs mt-0.5">Valeur : {lot.estimated_value}</p>}
                    </div>
                  ))}
                </div>
              </Section>
            )}

            <Section title="Analyse de pertinence">
              <ScoreBreakdown
                score_dimensions={opp.score_dimensions}
                impact_confidence={opp.impact_confidence}
                score_reasons={opp.score_reasons}
                score_penalties={opp.score_penalties}
                concerns={opp.concerns}
                missing_information={opp.missing_information}
              />
              <p className="text-xs text-gray-400 italic mt-3 border-t border-gray-100 pt-3">{DISCLAIMER}</p>
            </Section>

            {opp.procurement_criteria?.length > 0 && (
              <Section title="Critères d'achat BOAMP">
                <div className="flex flex-wrap gap-1">
                  {opp.procurement_criteria.map(c => (
                    <Chip key={c} size="sm" variant="flat" className="bg-green-50 text-green-700 text-xs">{c}</Chip>
                  ))}
                </div>
              </Section>
            )}

            <Section title="Liens">
              <div className="flex flex-col gap-2">
                <a
                  href={opp.source_url}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center gap-1.5 text-sm text-blue-600 hover:text-blue-800 underline"
                >
                  Consulter l'avis sur BOAMP ↗
                </a>
                {opp.procurement_document_url && (
                  <a
                    href={opp.procurement_document_url}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="inline-flex items-center gap-1.5 text-sm text-blue-600 hover:text-blue-800 underline"
                  >
                    Documents de consultation ↗
                  </a>
                )}
                <p className="text-xs text-gray-400 mt-1">Source officielle : BOAMP (boamp.fr)</p>
              </div>
            </Section>

            <Section title="Analyse IA">
              {!aiAnalysis && !aiLoading && (
                <div className="space-y-2">
                  <Button
                    size="sm"
                    variant="flat"
                    onPress={onAIAnalysis}
                    isDisabled={aiLoading}
                  >
                    Analyser avec l'IA
                  </Button>
                  {aiError && (
                    <div role="alert" className="text-sm text-red-600 bg-red-50 rounded p-2">
                      {aiError.includes('OPENAI_API_KEY')
                        ? <span>Analyse IA désactivée. Pour l'activer, configurez la variable d'environnement <code className="font-mono bg-red-100 px-1 rounded">OPENAI_API_KEY</code> côté backend.</span>
                        : aiError
                      }
                    </div>
                  )}
                </div>
              )}
              {aiLoading && (
                <div className="flex items-center gap-2 text-sm text-gray-600">
                  <Spinner size="sm" />
                  <span>Analyse en cours…</span>
                </div>
              )}
              {aiAnalysis && (
                <div className="space-y-3">
                  <div className="bg-amber-50 border border-amber-200 rounded p-2 text-xs text-amber-800 italic">
                    Analyse générée par IA — {DISCLAIMER}
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Résumé</div>
                    <p className="text-sm text-gray-700">{aiAnalysis.summary}</p>
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Adéquation expertise</div>
                    <p className="text-sm text-gray-700">{aiAnalysis.expertise_evidence}</p>
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Alignement impact</div>
                    <p className="text-sm text-gray-700">{aiAnalysis.impact_evidence}</p>
                  </div>
                  <div>
                    <div className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Risques & ambiguïtés</div>
                    <p className="text-sm text-gray-700">{aiAnalysis.risks}</p>
                  </div>
                  {aiAnalysis.review_questions?.length > 0 && (
                    <div>
                      <div className="text-xs font-semibold text-gray-500 uppercase tracking-wide mb-1">Questions à instruire</div>
                      <ul className="space-y-1">
                        {aiAnalysis.review_questions.map((q, i) => (
                          <li key={i} className="flex items-start gap-2 text-sm text-gray-700">
                            <span className="shrink-0 text-gray-400">{i + 1}.</span>
                            {q}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                  <div className="flex items-center gap-2">
                    <span className="text-xs text-gray-500">Confiance :</span>
                    <Chip size="sm" variant="flat" className={
                      aiAnalysis.confidence === 'high' ? 'bg-green-100 text-green-800' :
                      aiAnalysis.confidence === 'medium' ? 'bg-yellow-100 text-yellow-800' :
                      'bg-gray-100 text-gray-600'
                    }>
                      {confidenceLabel(aiAnalysis.confidence)}
                    </Chip>
                  </div>
                </div>
              )}
            </Section>

          </Drawer.Body>
        </Drawer.Dialog>
      </Drawer.Content>
    </Drawer>
  )
}
