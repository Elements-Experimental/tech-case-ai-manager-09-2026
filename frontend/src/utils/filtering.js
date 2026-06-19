function normalize(str) {
  return (str || '')
    .toLowerCase()
    .normalize('NFD')
    .replace(/\p{Mn}/gu, '')
}

export function filterOpportunities(opportunities, filters) {
  const {
    search = '',
    minScore = 55,
    expertiseArea = '',
    criterion = '',
    contractType = '',
    department = '',
    maxDays = 0,
  } = filters

  const searchNorm = normalize(search)

  return opportunities.filter((opp) => {
    if (opp.adjustedScore < minScore) return false

    if (searchNorm) {
      const haystack = normalize([
        opp.title,
        opp.buyer,
        opp.description || '',
        ...(opp.descriptors || []),
        ...(opp.cpv_codes || []),
      ].join(' '))
      if (!haystack.includes(searchNorm)) return false
    }

    if (expertiseArea) {
      const areaLower = normalize(expertiseArea)
      const combinedDescriptors = normalize((opp.descriptors || []).join(' '))
      const combinedTitle = normalize(opp.title)
      const topReasons = (opp.score_reasons || []).map(r => normalize(r.label)).join(' ')
      if (
        !combinedDescriptors.includes(areaLower) &&
        !combinedTitle.includes(areaLower) &&
        !topReasons.includes(areaLower)
      ) return false
    }

    if (criterion) {
      const critNorm = normalize(criterion)
      const criteria = (opp.procurement_criteria || []).map(c => normalize(c)).join(' ')
      if (!criteria.includes(critNorm)) return false
    }

    if (contractType) {
      const ctNorm = normalize(contractType)
      if (!normalize(opp.contract_type || '').includes(ctNorm)) return false
    }

    if (department) {
      const deptNorm = normalize(department)
      const deps = (opp.departments || []).map(d => normalize(d)).join(' ')
      if (!deps.includes(deptNorm)) return false
    }

    if (maxDays > 0 && opp.days_remaining > maxDays) return false

    return true
  })
}

export function getActiveFilterCount(filters) {
  let count = 0
  if (filters.search) count++
  if (filters.minScore && filters.minScore !== 55) count++
  if (filters.expertiseArea) count++
  if (filters.criterion) count++
  if (filters.contractType) count++
  if (filters.department) count++
  if (filters.maxDays) count++
  return count
}
