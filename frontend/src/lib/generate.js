import { API_BASE } from './api'

/**
 * Calls POST /generate and reads the event stream.
 * onPartial receives the sentences so far. Resolves to the final list, and throws
 * if the server reports an error or the stream ends without a sentence.
 */
export async function streamSentences({ profileId, conceptIds, excluded, signal, onPartial }) {
  const res = await fetch(`${API_BASE}/generate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      profile_id: profileId,
      concept_ids: conceptIds,
      excluded_sentences: excluded,
    }),
    signal,
  })
  if (!res.ok) throw new Error(`Generate failed: ${res.status}`)

  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  const partials = []
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break
    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop()

    for (const line of lines) {
      if (!line.startsWith('data: ')) continue
      const raw = line.slice(6).trim()
      if (raw === '[DONE]') continue
      const event = JSON.parse(raw)
      if (event.error) throw new Error(event.error)
      if (event.sentences?.length) return event.sentences
      if (event.partial) {
        partials.push(event.partial)
        onPartial([...partials])
      }
    }
  }

  // Connection dropped early: complete sentences that already arrived are still usable.
  if (partials.length) return partials
  throw new Error('No sentences received')
}
