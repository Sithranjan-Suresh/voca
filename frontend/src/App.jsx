import { useRef, useState } from 'react'
import ProfileToggle from './components/ProfileToggle'
import ContrastModeToggle from './components/ContrastModeToggle'
import CategoryGrid from './components/CategoryGrid'
import SelectionTray from './components/SelectionTray'
import GenerationResultPanel from './components/GenerationResultPanel'
import OnboardingSplash from './components/OnboardingSplash'
import Toast from './components/Toast'
import QuickStartScenarios from './components/QuickStartScenarios'
import SavedPhrases from './components/SavedPhrases'
import QuickEmergency from './components/QuickEmergency'
import AboutCard from './components/AboutCard'
import { streamSentences } from './lib/generate'
import './App.css'

const PROFILE_NAMES = { jordan: 'Jake', alex: 'Maria' }
const SLOW_AFTER_MS = 5000
const TIMEOUT_MS = 90000 // the free Render server can take about a minute to wake up

export default function App() {
  const [activeProfileId, setActiveProfileId] = useState('jordan')
  const [contrastMode, setContrastMode] = useState(false)
  const [selectedConceptIds, setSelectedConceptIds] = useState([])
  const [generationStatus, setGenerationStatus] = useState('idle')
  const [sentenceOptions, setSentenceOptions] = useState([])
  const [rejectedSentences, setRejectedSentences] = useState([])
  const [toast, setToast] = useState(null)
  const [showSplash, setShowSplash] = useState(true)
  const [streamingText, setStreamingText] = useState([])
  const [slow, setSlow] = useState(false)
  const trayRef = useRef(null)
  const resultRef = useRef(null)
  const requestRef = useRef(null)
  const toastTimer = useRef(null)

  function showToast(message) {
    clearTimeout(toastTimer.current)
    setToast(message)
    toastTimer.current = setTimeout(() => setToast(null), 3000)
  }

  function resetResults() {
    requestRef.current?.abort()
    setSentenceOptions([])
    setStreamingText([])
    setGenerationStatus('idle')
  }

  // Rejected sentences stay excluded until the selected ideas change.
  function changeConcepts(next) {
    setSelectedConceptIds(next)
    setRejectedSentences([])
  }

  function deselectConcept(id) {
    changeConcepts(selectedConceptIds.filter(x => x !== id))
  }

  function toggleConcept(id) {
    if (selectedConceptIds.includes(id)) deselectConcept(id)
    else changeConcepts([...selectedConceptIds, id])
  }

  function clearAll() {
    changeConcepts([])
    resetResults()
  }

  function handleSelectScenario(conceptIds) {
    changeConcepts(conceptIds)
    resetResults()
    setTimeout(() => trayRef.current?.scrollIntoView({ behavior: 'smooth', block: 'center' }), 100)
  }

  function handleProfileChange(profileId) {
    if (profileId === activeProfileId) return
    setActiveProfileId(profileId)
    resetResults()
    showToast(`Switched to ${PROFILE_NAMES[profileId]}`)
  }

  async function handleGenerate(excluded = rejectedSentences, profileId = activeProfileId) {
    // Only the newest request may update the screen.
    requestRef.current?.abort()
    const controller = new AbortController()
    requestRef.current = controller
    const slowTimer = setTimeout(() => {
      if (requestRef.current === controller) setSlow(true)
    }, SLOW_AFTER_MS)
    const timeout = setTimeout(() => controller.abort('timeout'), TIMEOUT_MS)

    setSlow(false)
    setSentenceOptions([])
    setStreamingText([])
    setGenerationStatus('loading')

    try {
      const sentences = await streamSentences({
        profileId,
        conceptIds: selectedConceptIds,
        excluded,
        signal: controller.signal,
        onPartial: partials => {
          if (controller.signal.aborted) return
          setStreamingText(partials)
          setGenerationStatus('streaming')
        },
      })
      if (controller.signal.aborted) return
      setSentenceOptions(sentences)
      setGenerationStatus('success')
      setTimeout(() => resultRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 100)
    } catch {
      const cancelled = controller.signal.aborted && controller.signal.reason !== 'timeout'
      if (!cancelled) setGenerationStatus('error')
    } finally {
      clearTimeout(slowTimer)
      clearTimeout(timeout)
    }
  }

  function handleReject(sentence) {
    const rejected = [...rejectedSentences, sentence]
    setRejectedSentences(rejected)
    handleGenerate(rejected)
  }

  function handleSwitchVoice() {
    const next = activeProfileId === 'jordan' ? 'alex' : 'jordan'
    setActiveProfileId(next)
    handleGenerate(rejectedSentences, next)
  }

  return (
    <>
      {showSplash && <OnboardingSplash onDismiss={() => setShowSplash(false)} />}
      {toast && <Toast message={toast} />}

      <div className={`app profile-${activeProfileId}${contrastMode ? ' high-contrast' : ''}`}>
        <header className="app-header">
          <div className="app-brand">
            <h1 className="app-title">Voca</h1>
            <span className="app-tagline">Tap ideas. Hear a sentence.</span>
          </div>
          <div className="header-controls">
            <ProfileToggle activeProfileId={activeProfileId} onChange={handleProfileChange} />
            <ContrastModeToggle enabled={contrastMode} onToggle={() => setContrastMode(v => !v)} />
          </div>
        </header>

        <main className="app-main">
          <AboutCard />

          <QuickEmergency />

          <QuickStartScenarios onSelectScenario={handleSelectScenario} />

          <CategoryGrid
            selectedConceptIds={selectedConceptIds}
            onToggle={toggleConcept}
          />

          <div ref={trayRef}>
            <SelectionTray
              selectedConceptIds={selectedConceptIds}
              onDeselect={deselectConcept}
              onGenerate={() => handleGenerate()}
              onClearAll={clearAll}
            />
          </div>

          <SavedPhrases profileId={activeProfileId} profileName={PROFILE_NAMES[activeProfileId]} />

          {generationStatus !== 'idle' && (
            <div ref={resultRef}>
            <GenerationResultPanel
              status={generationStatus}
              slow={slow}
              sentences={sentenceOptions}
              streamingText={streamingText}
              activeProfileId={activeProfileId}
              profileNames={PROFILE_NAMES}
              onReject={handleReject}
              onRetry={() => handleGenerate()}
              onSwitchProfile={handleSwitchVoice}
            />
            </div>
          )}
        </main>
      </div>
    </>
  )
}
