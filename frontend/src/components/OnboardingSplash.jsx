import { useEffect, useState, useRef } from 'react'

const DURATION = 8000

export default function OnboardingSplash({ onDismiss }) {
  const [visible, setVisible] = useState(true)
  const [progress, setProgress] = useState(100)
  const startRef = useRef(Date.now())
  const rafRef = useRef(null)

  useEffect(() => {
    const t = setTimeout(() => handleDismiss(), DURATION)

    function tick() {
      const elapsed = Date.now() - startRef.current
      const pct = Math.max(0, 100 - (elapsed / DURATION) * 100)
      setProgress(pct)
      if (pct > 0) rafRef.current = requestAnimationFrame(tick)
    }
    rafRef.current = requestAnimationFrame(tick)

    return () => {
      clearTimeout(t)
      cancelAnimationFrame(rafRef.current)
    }
  }, [])

  function handleDismiss() {
    cancelAnimationFrame(rafRef.current)
    setVisible(false)
    setTimeout(onDismiss, 300)
  }

  return (
    <div className={`splash-overlay${visible ? '' : ' splash-out'}`} onClick={handleDismiss}>
      <div className="splash-card">
        <div className="splash-icon" aria-hidden="true">🗣️</div>
        <h2 className="splash-title">Meet Voca</h2>
        <p className="splash-stat">
          <strong>More than 2 million Americans</strong> live with aphasia, usually after a
          stroke or brain injury. They know what they want to say but struggle to find the words.
        </p>
        <p className="splash-body">
          Most communication apps still ask you to build the sentence yourself. With Voca you{' '}
          <strong>tap a few ideas, pick a sentence, and it speaks for you.</strong>
        </p>
        <button className="splash-btn" onClick={handleDismiss}>
          Try Voca →
        </button>
        <div className="splash-progress-bar" aria-hidden="true">
          <div className="splash-progress-fill" style={{ width: `${progress}%` }} />
        </div>
        <p className="splash-skip">Tap anywhere to continue</p>
      </div>
    </div>
  )
}
