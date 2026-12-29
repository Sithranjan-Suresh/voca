import { useTTS } from '../hooks/useTTS'
import { toggleSaved, useSavedPhrases } from '../lib/savedPhrases'

export default function SentenceOption({ sentence, profileId, onReject }) {
  const { speaking, hdActive, speak } = useTTS(profileId)
  const isSpeaking = speaking === sentence
  const saved = useSavedPhrases(profileId).some(p => p.text === sentence)

  return (
    <div className="sentence-option">
      <p className="sentence-text">{sentence}</p>
      <div className="sentence-actions">
        <button
          className={`btn-speak${isSpeaking ? ' speaking' : ''}`}
          onClick={() => speak(sentence)}
          disabled={isSpeaking}
          aria-label={isSpeaking ? 'Speaking…' : `Speak: ${sentence}`}
        >
          <span className={`speak-icon${isSpeaking ? ' pulse' : ''}`} aria-hidden="true">🔊</span>
          {isSpeaking ? 'Speaking…' : 'Speak'}
          {hdActive && !isSpeaking && (
            <span className="hd-badge" title="HD voice by ElevenLabs">HD</span>
          )}
        </button>
        <button
          className={`btn-save${saved ? ' saved' : ''}`}
          onClick={() => toggleSaved(sentence, profileId)}
          aria-pressed={saved}
          aria-label={saved ? 'Remove from saved phrases' : 'Save this phrase'}
          title={saved ? 'Saved. Tap to remove.' : 'Save phrase'}
        >
          {saved ? '★' : '☆'}
        </button>
        <div className="reject-wrapper">
          <p className="reject-hint">Not right?</p>
          <button
            className="btn-reject"
            onClick={onReject}
            disabled={isSpeaking}
            aria-label="Reject this sentence and get another"
          >
            👎
          </button>
        </div>
      </div>
    </div>
  )
}
