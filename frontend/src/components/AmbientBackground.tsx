export default function AmbientBackground() {
  return (
    <>
      <style>{`
        @keyframes orb-drift-1 {
          0%   { transform: translate(0, 0); }
          100% { transform: translate(80px, 60px); }
        }
        @keyframes orb-drift-2 {
          0%   { transform: translate(0, 0); }
          100% { transform: translate(-70px, 50px); }
        }
        @keyframes orb-drift-3 {
          0%   { transform: translate(0, 0) rotate(0deg); }
          100% { transform: translate(40px, -60px) rotate(180deg); }
        }
      `}</style>

      {/* Orb 1 — teal */}
      <div
        style={{
          position: 'fixed',
          top: '15%',
          left: '10%',
          width: 300,
          height: 300,
          borderRadius: '50%',
          background: 'var(--teal)',
          filter: 'blur(120px)',
          opacity: 0.07,
          zIndex: 0,
          pointerEvents: 'none',
          animation: 'orb-drift-1 25s ease-in-out infinite alternate',
        }}
      />

      {/* Orb 2 — purple */}
      <div
        style={{
          position: 'fixed',
          top: '50%',
          right: '15%',
          width: 250,
          height: 250,
          borderRadius: '50%',
          background: 'var(--purple)',
          filter: 'blur(100px)',
          opacity: 0.05,
          zIndex: 0,
          pointerEvents: 'none',
          animation: 'orb-drift-2 30s ease-in-out infinite alternate',
        }}
      />

      {/* Orb 3 — blue */}
      <div
        style={{
          position: 'fixed',
          bottom: '20%',
          left: '40%',
          width: 200,
          height: 200,
          borderRadius: '50%',
          background: 'var(--blue)',
          filter: 'blur(80px)',
          opacity: 0.06,
          zIndex: 0,
          pointerEvents: 'none',
          animation: 'orb-drift-3 20s ease-in-out infinite alternate',
        }}
      />
    </>
  )
}
