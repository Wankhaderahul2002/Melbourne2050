import { nextTick, unref } from 'vue'

const PENDING_ACTIONS_KEY =
  'melbourne-liveability-ai-pending-actions-v2'

const NAVIGATION_STATE_KEY =
  'melbourne-liveability-ai-navigation-state-v2'

const MAX_STATE_AGE_MS = 5 * 60 * 1000

const ALLOWED_ACTIONS = new Set([
  'select_area',
  'set_year',
  'set_active_factors',
  'show_top_areas',
  'reset_view',
])

export function useAIActions({
  mode,
  router,

  activeYear,
  supportedYears,
  projectionYears,

  factors,
  activeFactors,
  preferences,
  priorities,
  appliedFilters,

  areaResults,
  selectedArea,

  compareMode,
  compareAreaA,
  compareAreaB,
  activeCompareSlot,
  comparePanelOpen,
  compareTrayExpanded,

  searchQuery,
  searchOpen,

  guideOpen,
  projectionYearOpen,
  findMyFitExpanded,
  topRecommendedExpanded,

  aiAssistantRef,
  liveabilityMapRef,
  topRecommendedAnchor,

  getAreaCode,
  getDefaultPreference,

  recalculateLiveabilityResults,
  applyActiveYearResults,
  closeCompare,
  resetViewToDefaults,
}) {
  /* GENERAL HELPERS */

  function normaliseText(value) {
    return String(value ?? '').trim().toLowerCase()
  }

  function getMode() {
    return unref(mode)
  }

  function appendActionNotice(text) {
    const notice = String(text ?? '').trim()

    if (!notice) {
      return
    }

    aiAssistantRef?.value?.appendActionNotice?.(notice)
  }

  /* SESSION STORAGE */

  function readStorage(key) {
    if (typeof window === 'undefined') {
      return null
    }

    try {
      const raw = window.sessionStorage.getItem(key)

      if (!raw) {
        return null
      }

      const parsed = JSON.parse(raw)

      if (
        !parsed ||
        typeof parsed !== 'object' ||
        Array.isArray(parsed)
      ) {
        return null
      }

      return parsed
    } catch (error) {
      console.warn(`Unable to read AI state (${key}):`, error)
      return null
    }
  }

  function writeStorage(key, value) {
    if (typeof window === 'undefined') {
      return
    }

    try {
      window.sessionStorage.setItem(
        key,
        JSON.stringify(value),
      )
    } catch (error) {
      console.warn(`Unable to save AI state (${key}):`, error)
    }
  }

  function clearStorage(key) {
    if (typeof window === 'undefined') {
      return
    }

    try {
      window.sessionStorage.removeItem(key)
    } catch (error) {
      console.warn(`Unable to clear AI state (${key}):`, error)
    }
  }

  function isFreshState(state) {
    const createdAt = Number(state?.created_at)

    return (
      Number.isFinite(createdAt) &&
      Date.now() - createdAt <= MAX_STATE_AGE_MS
    )
  }

  /* ACTION VALIDATION */

  function normaliseAIActions(actions) {
    if (!Array.isArray(actions)) {
      return []
    }

    const validActions = []

    for (const action of actions) {
      if (
        !action ||
        action.type !== 'ui_action' ||
        typeof action.action !== 'string'
      ) {
        console.warn(
          'Ignoring malformed AI action:',
          action,
        )
        continue
      }

      if (!ALLOWED_ACTIONS.has(action.action)) {
        console.warn(
          'Ignoring unsupported AI action:',
          action.action,
        )
        continue
      }

      const parameters =
        action.parameters &&
          typeof action.parameters === 'object' &&
          !Array.isArray(action.parameters)
          ? { ...action.parameters }
          : {}

      validActions.push({
        type: 'ui_action',
        action: action.action,
        parameters,
      })
    }

    return validActions
  }

  /* PENDING ACTION QUEUE */

  function savePendingActions(actions) {
    const normalised = normaliseAIActions(actions)

    if (normalised.length === 0) {
      clearStorage(PENDING_ACTIONS_KEY)
      return
    }

    writeStorage(PENDING_ACTIONS_KEY, {
      created_at: Date.now(),
      actions: normalised,
    })
  }

  function takePendingActions() {
    const stored = readStorage(PENDING_ACTIONS_KEY)

    clearStorage(PENDING_ACTIONS_KEY)

    if (!stored || !isFreshState(stored)) {
      return []
    }

    return normaliseAIActions(stored.actions)
  }

  /* YEAR HELPERS */

  function getSupportedYears() {
    const years = unref(supportedYears)

    if (!Array.isArray(years)) {
      return []
    }

    return [
      ...new Set(
        years
          .map(Number)
          .filter(Number.isFinite),
      ),
    ].sort((a, b) => a - b)
  }

  function getProjectionYears() {
    const years = unref(projectionYears)

    if (!Array.isArray(years)) {
      return []
    }

    return [
      ...new Set(
        years
          .map(Number)
          .filter(Number.isFinite),
      ),
    ].sort((a, b) => a - b)
  }

  function getCurrentYear() {
    const projections = new Set(getProjectionYears())
    const supported = getSupportedYears()

    return (
      supported.find((year) => !projections.has(year)) ??
      supported[0] ??
      Number(unref(activeYear))
    )
  }

  function getClosestProjectionYear(requestedYear) {
    const years = getProjectionYears()

    if (years.length === 0) {
      return null
    }

    if (years.includes(requestedYear)) {
      return requestedYear
    }

    return years.reduce((closest, year) => {
      const currentDifference = Math.abs(
        year - requestedYear,
      )

      const closestDifference = Math.abs(
        closest - requestedYear,
      )

      if (currentDifference < closestDifference) {
        return year
      }

      if (
        currentDifference === closestDifference &&
        year > closest
      ) {
        return year
      }

      return closest
    }, years[0])
  }

  function resolveRequestedYear(requestedYear) {
    if (!Number.isFinite(requestedYear)) {
      return null
    }

    const supported = getSupportedYears()

    if (supported.length > 0) {
      const minimum = Math.min(...supported)
      const maximum = Math.max(...supported)

      if (
        requestedYear < minimum ||
        requestedYear > maximum
      ) {
        return null
      }
    }

    const currentYear = Number(getCurrentYear())

    if (requestedYear === currentYear) {
      return currentYear
    }

    if (requestedYear < currentYear) {
      return null
    }

    return getClosestProjectionYear(requestedYear)
  }

  /* AREA HELPERS */

  function getCurrentAreaResults() {
    const results = unref(areaResults)

    return Array.isArray(results) ? results : []
  }

  function getAreaByCode(code) {
    const requestedCode = String(code ?? '').trim()

    if (!requestedCode) {
      return null
    }

    return (
      getCurrentAreaResults().find(
        (area) =>
          String(getAreaCode(area)).trim() === requestedCode,
      ) ?? null
    )
  }

  function getAreaByName(name) {
    const requestedName = normaliseText(name)

    if (!requestedName) {
      return null
    }

    return (
      getCurrentAreaResults().find(
        (area) =>
          normaliseText(area?.name) === requestedName,
      ) ?? null
    )
  }

  function findAreaForAction(parameters) {
    const code = String(
      parameters?.sa2_code ?? '',
    ).trim()

    /*
     * SA2 code is the primary identifier.
     *
     * If the backend supplies a code,
     * do not silently switch to a
     * same-name area if that code
     * cannot be found.
     */
    if (code) {
      return getAreaByCode(code)
    }

    return getAreaByName(parameters?.area)
  }

  /* NAVIGATION STATE */

  function clonePlainValue(value, fallback) {
    try {
      return JSON.parse(JSON.stringify(value))
    } catch {
      return fallback
    }
  }

  function createNavigationState() {
    return {
      created_at: Date.now(),

      active_factors: [
        ...(Array.isArray(unref(activeFactors))
          ? unref(activeFactors)
          : []),
      ],

      preferences: clonePlainValue(
        unref(preferences) ?? {},
        {},
      ),

      priorities: clonePlainValue(
        unref(priorities) ?? {},
        {},
      ),

      applied_filters: clonePlainValue(
        unref(appliedFilters) ?? [],
        [],
      ),

      selected_area_code:
        getAreaCode(unref(selectedArea)) || null,

      compare_area_a_code:
        getAreaCode(unref(compareAreaA)) || null,

      compare_area_b_code:
        getAreaCode(unref(compareAreaB)) || null,

      compare_mode: unref(compareMode) === true,

      active_compare_slot:
        unref(activeCompareSlot) ?? null,

      compare_panel_open:
        unref(comparePanelOpen) === true,

      compare_tray_expanded:
        unref(compareTrayExpanded) === true,

      search_query: String(
        unref(searchQuery) ?? '',
      ),

      guide_open: unref(guideOpen) === true,

      projection_year_open:
        unref(projectionYearOpen) === true,

      find_my_fit_expanded:
        unref(findMyFitExpanded) === true,

      top_recommended_expanded:
        unref(topRecommendedExpanded) === true,
    }
  }

  function saveNavigationState() {
    writeStorage(
      NAVIGATION_STATE_KEY,
      createNavigationState(),
    )
  }

  function restoreNavigationState() {
    const stored = readStorage(NAVIGATION_STATE_KEY)

    clearStorage(NAVIGATION_STATE_KEY)

    if (!stored || !isFreshState(stored)) {
      return false
    }

    const factorList = unref(factors)

    const validFactorKeys = new Set(
      (Array.isArray(factorList) ? factorList : [])
        .map((factor) => factor?.key)
        .filter(Boolean),
    )

    if (Array.isArray(stored.active_factors)) {
      const nextFactors = [
        ...new Set(stored.active_factors),
      ].filter(
        (key) =>
          typeof key === 'string' &&
          validFactorKeys.has(key),
      )

      /*
       * Empty [] is intentionally
       * preserved because the backend
       * currently allows
       * set_active_factors: [].
       */
      if (
        nextFactors.length ===
        stored.active_factors.length
      ) {
        activeFactors.value = nextFactors
      }
    }

    if (
      stored.preferences &&
      typeof stored.preferences === 'object' &&
      !Array.isArray(stored.preferences)
    ) {
      const nextPreferences = {
        ...unref(preferences),
      }

      for (
        const factor of Array.isArray(factorList)
          ? factorList
          : []
      ) {
        const key = factor?.key

        if (
          !key ||
          !Object.prototype.hasOwnProperty.call(
            stored.preferences,
            key,
          )
        ) {
          continue
        }

        const storedPreference =
          stored.preferences[key]

        if (
          storedPreference &&
          typeof storedPreference === 'object' &&
          !Array.isArray(storedPreference)
        ) {
          nextPreferences[key] = {
            ...(nextPreferences[key] ?? {}),
            ...storedPreference,
          }
        }
      }

      preferences.value = nextPreferences
    }

    if (
      stored.priorities &&
      typeof stored.priorities === 'object' &&
      !Array.isArray(stored.priorities)
    ) {
      const nextPriorities = {
        ...unref(priorities),
      }

      for (
        const factor of Array.isArray(factorList)
          ? factorList
          : []
      ) {
        const key = factor?.key
        const value = Number(
          stored.priorities[key],
        )

        if (
          key &&
          Number.isFinite(value)
        ) {
          nextPriorities[key] = value
        }
      }

      priorities.value = nextPriorities
    }

    appliedFilters.value = Array.isArray(
      stored.applied_filters,
    )
      ? clonePlainValue(
        stored.applied_filters,
        [],
      )
      : []

    /*
     * Recalculate BEFORE resolving
     * selected/comparison areas so the
     * stored codes point to the newly
     * calculated current-year objects.
     */
    recalculateLiveabilityResults()

    selectedArea.value = getAreaByCode(
      stored.selected_area_code,
    )

    compareAreaA.value = getAreaByCode(
      stored.compare_area_a_code,
    )

    compareAreaB.value = getAreaByCode(
      stored.compare_area_b_code,
    )

    compareMode.value =
      stored.compare_mode === true

    activeCompareSlot.value =
      ['A', 'B'].includes(
        stored.active_compare_slot,
      )
        ? stored.active_compare_slot
        : null

    comparePanelOpen.value =
      stored.compare_panel_open === true &&
      Boolean(
        compareAreaA.value &&
        compareAreaB.value,
      )

    compareTrayExpanded.value =
      stored.compare_tray_expanded === true

    searchQuery.value =
      typeof stored.search_query === 'string'
        ? stored.search_query
        : ''

    searchOpen.value = false

    guideOpen.value =
      stored.guide_open === true

    projectionYearOpen.value =
      stored.projection_year_open === true

    findMyFitExpanded.value =
      stored.find_my_fit_expanded === true

    topRecommendedExpanded.value =
      stored.top_recommended_expanded === true

    return true
  }

  /* UI PREPARATION */

  function prepareForProjectionYear() {
    findMyFitExpanded.value = false
    topRecommendedExpanded.value = false
    projectionYearOpen.value = true
    guideOpen.value = false
    searchOpen.value = false
  }

  function prepareForCurrentYear() {
    projectionYearOpen.value = false
    topRecommendedExpanded.value = false
    guideOpen.value = false
    searchOpen.value = false
  }

  /* ACTION: SELECT AREA */

  function handleSelectArea(parameters) {
    const area = findAreaForAction(parameters)

    if (!area) {
      console.warn(
        'AI select_area could not be applied:',
        parameters,
      )

      appendActionNotice(
        'I could not apply that area selection because the requested area is not available in the current map data.',
      )

      return {
        navigated: false,
        applied: false,
      }
    }

    if (unref(compareMode) === true) {
      closeCompare()
    }

    selectedArea.value = area
    searchQuery.value = area?.name ?? ''
    searchOpen.value = false
    guideOpen.value = false

    return {
      navigated: false,
      applied: true,
    }
  }

  /* ACTION: SET ACTIVE FACTORS */

  function handleSetActiveFactors(parameters) {
    if (!Array.isArray(parameters?.factors)) {
      console.warn(
        'AI set_active_factors has invalid parameters:',
        parameters,
      )

      appendActionNotice(
        'I could not apply that factor change because the returned factor list was invalid.',
      )

      return {
        navigated: false,
        applied: false,
      }
    }

    const factorList = unref(factors)

    const validKeys = new Set(
      (Array.isArray(factorList) ? factorList : [])
        .map((factor) => factor?.key)
        .filter(Boolean),
    )

    const requested = [
      ...new Set(parameters.factors),
    ]

    const valid = requested.every(
      (key) =>
        typeof key === 'string' &&
        validKeys.has(key),
    )

    /*
     * Reject the WHOLE action if even
     * one factor is invalid.
     *
     * Never partially apply an AI
     * request such as:
     * ["housing", "nightlife"].
     */
    if (!valid) {
      console.warn(
        'AI set_active_factors contained unsupported factors:',
        parameters.factors,
      )

      appendActionNotice(
        'I could not apply that factor change because it included a factor that is not available in the current interface.',
      )

      return {
        navigated: false,
        applied: false,
      }
    }

    activeFactors.value = requested
    findMyFitExpanded.value = true
    topRecommendedExpanded.value = false

    recalculateLiveabilityResults()

    return {
      navigated: false,
      applied: true,
    }
  }

  /* ACTION: SHOW TOP AREAS */

  async function handleShowTopAreas() {
    findMyFitExpanded.value = false
    projectionYearOpen.value = false
    topRecommendedExpanded.value = true
    guideOpen.value = false
    searchOpen.value = false

    await nextTick()

    topRecommendedAnchor?.value?.scrollIntoView?.({
      behavior: 'smooth',
      block: 'nearest',
    })

    return {
      navigated: false,
      applied: true,
    }
  }

  /* ACTION: SET YEAR */

  async function handleSetYear(
    parameters,
    remainingActions,
  ) {
    const requestedYear = Number(
      parameters?.year,
    )

    if (!Number.isFinite(requestedYear)) {
      console.warn(
        'AI set_year has invalid parameters:',
        parameters,
      )

      appendActionNotice(
        'I could not change the year because the returned year was invalid.',
      )

      return {
        navigated: false,
        applied: false,
      }
    }

    const resolvedYear =
      resolveRequestedYear(requestedYear)

    if (!Number.isFinite(resolvedYear)) {
      console.warn(
        'AI requested a year outside the current frontend configuration:',
        requestedYear,
      )

      appendActionNotice(
        `${requestedYear} is not available in the current year selector, so the view was not changed.`,
      )

      return {
        navigated: false,
        applied: false,
      }
    }

    /*
     * Important:
     *
     * BE may currently accept a year
     * that the FE does not expose
     * directly.
     *
     * If we map it to the closest UI
     * year, tell the user explicitly so
     * the chat and actual screen never
     * silently disagree.
     */
    if (resolvedYear !== requestedYear) {
      appendActionNotice(
        `${requestedYear} is not available in the current year selector, so I have shown the closest available projection year, ${resolvedYear}.`,
      )
    }

    const currentYear = Number(
      getCurrentYear(),
    )

    /*
     * CURRENT / TODAY
     */
    if (resolvedYear === currentYear) {
      prepareForCurrentYear()

      if (getMode() === 'today') {
        activeYear.value = currentYear
        applyActiveYearResults()

        return {
          navigated: false,
          applied: true,
        }
      }

      /*
       * Projection -> Today causes the
       * component to remount.
       *
       * Preserve both current UI state
       * and any remaining AI actions.
       */
      saveNavigationState()
      savePendingActions(remainingActions)

      await router.push({
        name: 'today',
      })

      return {
        navigated: true,
        applied: true,
      }
    }

    /*
     * PROJECTION YEAR
     */
    prepareForProjectionYear()

    if (getMode() === 'future') {
      activeYear.value = resolvedYear
      applyActiveYearResults()

      await router.replace({
        name: 'projection',
        query: {
          ...router.currentRoute.value.query,
          year: String(resolvedYear),
        },
      })

      return {
        navigated: false,
        applied: true,
      }
    }

    /*
     * Today -> Projection causes a
     * remount.
     *
     * Save application state BEFORE
     * navigation and save the remaining
     * actions separately.
     */
    saveNavigationState()
    savePendingActions(remainingActions)

    await router.push({
      name: 'projection',
      query: {
        year: String(resolvedYear),
      },
    })

    return {
      navigated: true,
      applied: true,
    }
  }

  /* ACTION: RESET VIEW */

  async function handleResetView(remainingActions) {
    /*
     * Do not restore old navigation
     * state after an explicit reset.
     */
    clearStorage(NAVIGATION_STATE_KEY)

    if (typeof resetViewToDefaults === 'function') {
      resetViewToDefaults()
    }

    const currentYear = Number(
      getCurrentYear(),
    )

    if (getMode() === 'today') {
      activeYear.value = currentYear
      applyActiveYearResults()

      savePendingActions([])

      return {
        navigated: false,
        applied: true,
      }
    }

    /*
     * Reset from Projection -> Today.
     *
     * We intentionally DO NOT save
     * navigation state here because the
     * point of reset is to return to
     * defaults.
     *
     * We only preserve any actions that
     * the backend placed AFTER reset.
     */
    savePendingActions(remainingActions)

    await router.push({
      name: 'today',
    })

    return {
      navigated: true,
      applied: true,
    }
  }

  /* ACTION EXECUTION */

  async function executeAction(
    action,
    remainingActions,
  ) {
    switch (action.action) {
      case 'select_area':
        return handleSelectArea(
          action.parameters,
        )

      case 'set_year':
        return handleSetYear(
          action.parameters,
          remainingActions,
        )

      case 'set_active_factors':
        return handleSetActiveFactors(
          action.parameters,
        )

      case 'show_top_areas':
        return handleShowTopAreas()

      case 'reset_view':
        return handleResetView(
          remainingActions,
        )

      default:
        return {
          navigated: false,
          applied: false,
        }
    }
  }

  async function handleAIActions(actions) {
    const queue = normaliseAIActions(actions)

    if (queue.length === 0) {
      return
    }

    /*
     * Always execute the exact order
     * returned in response.actions[].
     *
     * We do NOT reorder based on the
     * user's sentence.
     */
    for (
      let index = 0;
      index < queue.length;
      index += 1
    ) {
      const action = queue[index]

      const remainingActions = queue.slice(
        index + 1,
      )

      const result = await executeAction(
        action,
        remainingActions,
      )

      /*
       * Once navigation starts the
       * current component may unmount.
       *
       * Remaining actions were already
       * persisted by the route-changing
       * handler, so execution must stop
       * here.
       */
      if (result?.navigated === true) {
        return
      }
    }
  }

  /* RESTORE AFTER ROUTE CHANGE */

  async function restoreAIAfterLoad() {
    /*
     * Call this only AFTER:
     * - config is loaded
     * - areas are loaded
     * - positions/results are loaded
     *
     * This ensures area codes can be
     * resolved against the new route's
     * actual current-year results.
     */
    restoreNavigationState()

    await nextTick()

    const pendingActions =
      takePendingActions()

    if (pendingActions.length === 0) {
      return
    }

    await handleAIActions(pendingActions)
  }

  /* RESET CLIENT-SIDE AI ACTION SESSION */

  function clearAIActionSessionState() {
    clearStorage(PENDING_ACTIONS_KEY)
    clearStorage(NAVIGATION_STATE_KEY)
  }

  return {
    handleAIActions,
    restoreAIAfterLoad,
    clearAIActionSessionState,

    normaliseAIActions,

    getCurrentYear,
    resolveRequestedYear,
  }
}
