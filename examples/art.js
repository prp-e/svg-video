function draw(cue, progress, cover) {
  const phase = cover ? 0.78 : (cue.scene === "question" ? 0 : 0.35) + progress * (cue.scene === "question" ? 0.35 : 0.65)
