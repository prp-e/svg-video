function draw(cue, progress, cover) {
  const phase = cover ? 0.78 : (cue.scene === "question" ? 0 : 0.35) + progress * (cue.scene === "question" ? 0.35 : 0.65)
  const altitude = 1.24 - phase * 0.86
  const length = 212 / Math.tan(altitude)
  const paper = "#fff2d6", ink = "#153f42", sun = "#e86535"
  const escape = text => text.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;")
  const words = cue.text.split(" ")
  const lines = words.length > 5 ? [words.slice(0, 4), words.slice(4)] : [words]
