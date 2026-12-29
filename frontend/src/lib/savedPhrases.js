import { useSyncExternalStore } from 'react'

const KEY = 'voca_saved_phrases'
const MAX_SAVED = 100
const listeners = new Set()
let phrases = load()

function load() {
  try {
    const raw = JSON.parse(localStorage.getItem(KEY) || '[]')
    // Early versions stored plain strings.
    return raw.map(item => (typeof item === 'string' ? { text: item, profileId: 'jordan' } : item))
  } catch {
    return []
  }
}

function update(next) {
  phrases = next
  try {
    localStorage.setItem(KEY, JSON.stringify(next))
  } catch { /* storage blocked or full: keep phrases for this visit */ }
  listeners.forEach(notify => notify())
}

// Another tab changed the list.
window.addEventListener('storage', e => {
  if (e.key !== KEY && e.key !== null) return
  phrases = load()
  listeners.forEach(notify => notify())
})

const matches = (text, profileId) => p => p.text === text && p.profileId === profileId

export function toggleSaved(text, profileId) {
  const isSame = matches(text, profileId)
  update(
    phrases.some(isSame)
      ? phrases.filter(p => !isSame(p))
      : [{ text, profileId }, ...phrases].slice(0, MAX_SAVED)
  )
}

/** Saved phrases for one profile. Every component using this stays in sync. */
export function useSavedPhrases(profileId) {
  const all = useSyncExternalStore(
    notify => {
      listeners.add(notify)
      return () => listeners.delete(notify)
    },
    () => phrases
  )
  return all.filter(p => p.profileId === profileId)
}
