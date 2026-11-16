export function LogoMark({ size = 28 }: { size?: number }) {
  return (
    <svg width={size} height={size} viewBox="0 0 32 32" aria-hidden="true">
      <defs>
        <linearGradient id="lg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#7aa2ff" /><stop offset="1" stopColor="#a78bfa" /></linearGradient>
      </defs>
      <g transform="rotate(-14 9 18)"><rect x="3" y="7" width="8" height="17" rx="2.2" fill="url(#lg)" opacity="0.38" /></g>
      <g transform="rotate(-3 16 18)"><rect x="12" y="6" width="8" height="18" rx="2.2" fill="url(#lg)" opacity="0.7" /></g>
      <g transform="rotate(12 24 18)"><rect x="21" y="5" width="8" height="19" rx="2.2" fill="url(#lg)" /><circle cx="25" cy="10.5" r="1.3" fill="#07090d" /><circle cx="25" cy="17.5" r="1.3" fill="#07090d" /></g>
    </svg>
  );
}
export function Logo({ size = 28 }: { size?: number }) {
  return (
    <span className="inline-flex items-center gap-2.5">
      <LogoMark size={size} />
      <span className="text-[17px] font-semibold tracking-[-0.02em]">Market<span className="text-brand"> Domino</span></span>
    </span>
  );
}
