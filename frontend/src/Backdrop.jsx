// 純裝飾的 HUD 舞台背景。靜態的光暈畫在 .backdrop 自己的背景，會動的才各自成層
const PARTICLES = Array.from({ length: 24 }, (_, i) => ({
  left: `${(i * 41 + 7) % 100}%`,
  animationDelay: `${-((i * 1.7) % 12)}s`,
  animationDuration: `${9 + (i % 5) * 2}s`,
}))

export default function Backdrop() {
  return (
    <div className="backdrop" aria-hidden="true">
      <div className="beam beam-left" />
      <div className="beam beam-right" />
      <div className="orb" />
      <div className="floor">
        <div className="grid" />
      </div>
      {PARTICLES.map((style, i) => (
        <span key={i} className="particle" style={style} />
      ))}
      <div className="scanlines" />
      <div className="sweep" />
    </div>
  )
}
