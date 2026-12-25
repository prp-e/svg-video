function draw(cue, progress, cover) {
  const phase = cover ? 0.78 : (cue.scene === "question" ? 0 : 0.35) + progress * (cue.scene === "question" ? 0.35 : 0.65)
  const altitude = 1.24 - phase * 0.86
  const length = 212 / Math.tan(altitude)
  const paper = "#fff2d6", ink = "#153f42", sun = "#e86535"
  const escape = text => text.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;")
  const words = cue.text.split(" ")
  const lines = words.length > 5 ? [words.slice(0, 4), words.slice(4)] : [words]
  const captions = lines.map((row, i) => `<text x="540" y="${1320 + i * 112}" font-size="78" text-anchor="middle" direction="rtl" font-weight="bold" font-family="Vazirmatn, sans-serif" fill="${ink}">${escape(row.join(" "))}</text>`).join("")
  return `<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="1920" viewBox="0 0 1080 1920">
    <rect width="1080" height="1920" fill="${paper}"/>
    <path d="M75 1100H1005" stroke="${ink}" stroke-width="5"/>
    <circle cx="${432 - 315 * Math.cos(altitude)}" cy="${888 - 315 * Math.sin(altitude)}" r="85" fill="${sun}"/>
    <path d="M${432 - 315 * Math.cos(altitude)} ${888 - 315 * Math.sin(altitude)} L${432 + length} 1100" stroke="${sun}" stroke-width="4" stroke-dasharray="14 12"/>
    <path d="M432 1100h${length}" stroke="#60817a" stroke-width="22" stroke-linecap="round"/>
    <rect x="416" y="888" width="32" height="220" rx="8" fill="${ink}"/>
    ${captions}
  </svg>`
}
