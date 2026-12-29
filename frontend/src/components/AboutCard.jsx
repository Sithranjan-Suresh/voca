import { motion } from 'framer-motion'

export default function AboutCard() {
  return (
    <motion.div
      className="about-card"
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: 0.2, type: 'spring', stiffness: 120, damping: 14 }}
      role="region"
      aria-label="About Voca"
    >
      <p className="about-stat">
        More than <span className="about-stat-number">2 million</span> Americans live with aphasia,
        usually after a stroke or brain injury.
      </p>
      <p className="about-body">
        Imagine needing to say <em>"my chest hurts"</em> and not being able to find the words.
        Most communication apps still ask you to put the sentence together, which is the part
        aphasia makes hard.
      </p>
      <p className="about-differentiator">
        Tap a few ideas and Voca writes the full sentence, then says it out loud.
      </p>
    </motion.div>
  )
}
