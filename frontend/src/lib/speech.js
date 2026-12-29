import { API_BASE } from './api'

/**
 * One player for the whole app, so a new phrase always replaces the one playing.
 * Tries the ElevenLabs voice when the server says it works, and otherwise uses the
 * browser's own speech.
 */
const HD_TIMEOUT_MS = 6000
const HD_RETRY_MS = 10 * 60 * 1000

let state = { speaking: null, hdActive: false }
const listeners = new Set()
let playId = 0
let audio = null
let utterance = null // keep a reference: Chrome drops onend if this is garbage collected
let watchdog = null
let lastHdCheck = 0

function setState(patch) {
  state = { ...state, ...patch }
  listeners.forEach(notify => notify())
}

export const getSpeechState = () => state

export function subscribeSpeech(notify) {
  listeners.add(notify)
  return () => listeners.delete(notify)
}

/** Ask the server whether the HD voice works. Never makes speaking wait. */
export async function checkHdVoice() {
  if (state.hdActive || (lastHdCheck && Date.now() - lastHdCheck < HD_RETRY_MS)) return
  lastHdCheck = Date.now()
  try {
    const res = await fetch(`${API_BASE}/tts/status`)
    if (res.ok) setState({ hdActive: true })
  } catch { /* offline or server down: browser speech still works */ }
}

function stopCurrent() {
  clearTimeout(watchdog)
  if (audio) {
    audio.pause()
    URL.revokeObjectURL(audio.src)
    audio = null
  }
  window.speechSynthesis?.cancel()
}

function finish(id) {
  if (id !== playId) return
  stopCurrent()
  setState({ speaking: null })
}

/** localOnly skips the network completely. Emergency phrases use it. */
export async function speak(text, profileId, { localOnly = false } = {}) {
  if (state.speaking === text) return
  const id = ++playId
  stopCurrent()
  setState({ speaking: text })

  if (localOnly || !state.hdActive) {
    if (!localOnly) checkHdVoice()
    speakLocally(text, profileId, id)
    return
  }

  try {
    const res = await fetch(`${API_BASE}/tts`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text, profile_id: profileId }),
      signal: AbortSignal.timeout(HD_TIMEOUT_MS),
    })
    if (!res.ok) throw new Error(`HD voice failed: ${res.status}`)
    const blob = await res.blob()
    if (id !== playId) return
    audio = new Audio(URL.createObjectURL(blob))
    audio.onended = () => finish(id)
    await audio.play()
  } catch {
    if (id !== playId) return
    lastHdCheck = Date.now()
    setState({ hdActive: false })
    speakLocally(text, profileId, id)
  }
}

const VOICE_NAMES = {
  jordan: /\b(male|guy|david|mark|andrew|alex|daniel|aaron|fred|tom)\b/i,
  alex: /\b(female|aria|jenny|zira|samantha|ava|karen|victoria|susan)\b/i,
}

/** An English voice that suits the profile, preferring ones that work offline. */
function pickVoice(profileId) {
  const english = window.speechSynthesis.getVoices().filter(v => /^en/i.test(v.lang))
  const suited = english.filter(v => VOICE_NAMES[profileId]?.test(v.name))
  return suited.find(v => v.localService) || suited[0] || null
}

function speakLocally(text, profileId, id) {
  if (!('speechSynthesis' in window)) {
    finish(id)
    return
  }
  utterance = new SpeechSynthesisUtterance(text)
  utterance.lang = 'en-US'
  const voice = pickVoice(profileId)
  if (voice) utterance.voice = voice
  utterance.rate = 0.92
  utterance.onend = () => finish(id)
  utterance.onerror = () => finish(id)
  window.speechSynthesis.speak(utterance)
  // Some browsers never fire onend. Don't leave the button stuck on "Speaking…".
  watchdog = setTimeout(() => finish(id), 5000 + text.length * 150)
}

// Chrome loads its voice list on first request, so ask early.
window.speechSynthesis?.getVoices()
