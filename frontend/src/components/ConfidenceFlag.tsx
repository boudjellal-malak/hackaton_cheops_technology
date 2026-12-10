import type { Confidence } from "../types";

interface ConfidenceFlagProps {
  confidence: Confidence;
}

const CONFIG = {
  high: {
    color: "#22C55E",
    label: "Confiance élevée",
  },
  medium: {
    color: "#FACC15",
    label: "Confiance moyenne",
  },
  low: {
    color: "#EF4444",
    label: "Confiance faible, à vérifier",
  },
} as const;

export function ConfidenceFlag({ confidence }: ConfidenceFlagProps) {
  const config = CONFIG[confidence];

  return (
    <div className="flex items-center gap-3 px-4 py-3 bg-[#0B0D10] border border-[#2A3038] rounded">
      {/* Drapeau SVG avec animation d'ondulation */}
      <svg
        viewBox="0 0 32 32"
        className="w-8 h-8 flex-shrink-0"
        aria-hidden="true"
      >
        {/* Mât */}
        <line
          x1="6"
          y1="4"
          x2="6"
          y2="28"
          stroke="#A7AFBA"
          strokeWidth="2"
          strokeLinecap="round"
        />
        {/* Drapeau ondulant */}
        <path
          d="M6 6 Q12 4, 18 6 T30 6 L30 16 Q24 18, 18 16 T6 16 Z"
          fill={config.color}
          className="flag-wave"
        >
          <animate
            attributeName="d"
            dur="2s"
            repeatCount="indefinite"
            values="
              M6 6 Q12 4, 18 6 T30 6 L30 16 Q24 18, 18 16 T6 16 Z;
              M6 6 Q12 8, 18 6 T30 6 L30 16 Q24 14, 18 16 T6 16 Z;
              M6 6 Q12 4, 18 6 T30 6 L30 16 Q24 18, 18 16 T6 16 Z
            "
          />
        </path>
      </svg>

      {/* Texte */}
      <span
        className="font-['Barlow_Condensed'] font-bold italic uppercase tracking-wide text-base"
        style={{ color: config.color }}
      >
        {config.label}
      </span>
    </div>
  );
}