import { useEffect, useSyncExternalStore } from 'react'
import { checkHdVoice, getSpeechState, speak, subscribeSpeech } from '../lib/speech'

/** speaking is the text being spoken right now, or null. */
export function useTTS(profileId) {
  const { speaking, hdActive } = useSyncExternalStore(subscribeSpeech, getSpeechState)

  useEffect(() => { checkHdVoice() }, [])

  return { speaking, hdActive, speak: (text, options) => speak(text, profileId, options) }
}
