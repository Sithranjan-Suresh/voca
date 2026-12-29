import { useTTS } from '../hooks/useTTS'
import { toggleSaved, useSavedPhrases } from '../lib/savedPhrases'

export default function SavedPhrases({ profileId, profileName }) {
  const phrases = useSavedPhrases(profileId)
  const { speaking, speak } = useTTS(profileId)

  if (phrases.length === 0) return null

  return (
    <div className="saved-phrases-panel" role="region" aria-label="Saved phrases">
      <p className="saved-phrases-title">★ {profileName}'s saved phrases</p>
      <p className="saved-phrases-hint">Caregivers: star a sentence to keep it here for next time.</p>
      {phrases.map(({ text }) => (
        <div key={text} className="saved-phrase-row">
          <p className="saved-phrase-text">{text}</p>
          <div className="saved-phrase-actions">
            <button
              className={`btn-speak-sm${speaking === text ? ' speaking' : ''}`}
              onClick={() => speak(text)}
              disabled={speaking === text}
              aria-label={`Speak: ${text}`}
            >
              🔊 {speaking === text ? 'Speaking…' : 'Speak'}
            </button>
            <button
              className="btn-remove-saved"
              onClick={() => toggleSaved(text, profileId)}
              aria-label={`Remove saved phrase: ${text}`}
            >
              ✕
            </button>
          </div>
        </div>
      ))}
    </div>
  )
}
