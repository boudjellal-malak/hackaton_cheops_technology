import { useEffect, useRef } from "react";

export function Circuit() {
  const pathRef = useRef<SVGPathElement>(null);
  const carRef = useRef<SVGGElement>(null);

  useEffect(() => {
    const path = pathRef.current;
    if (!path) return;

    const pathLength = path.getTotalLength();

    // Animation du tracé
    path.style.strokeDasharray = `${pathLength}`;
    path.style.strokeDashoffset = `${pathLength}`;
    path.style.animation = "drawPath 2s ease-out forwards";
  }, []);

  return (
    <div className="relative w-full">
      <svg
        viewBox="0 0 700 350"
        className="w-full h-auto"
        style={{ maxHeight: "400px" }}
      >
        {/* Tracé du circuit */}
        <path
          ref={pathRef}
          d="M90 300 L560 300 C640 300 680 260 650 215 C625 178 560 195 535 160 C510 125 560 90 520 60 C480 32 420 60 400 105 C382 145 330 150 290 120 C240 84 170 70 115 110 C60 150 30 190 35 240 C38 280 60 300 90 300 Z"
          fill="none"
          stroke="#2A3038"
          strokeWidth="8"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        
        {/* Ligne de départ à damier */}
        <g transform="translate(90, 290)">
          <rect x="0" y="0" width="8" height="8" fill="#F4F4F2" />
          <rect x="8" y="0" width="8" height="8" fill="#0B0D10" />
          <rect x="16" y="0" width="8" height="8" fill="#F4F4F2" />
          <rect x="24" y="0" width="8" height="8" fill="#0B0D10" />
          <rect x="0" y="8" width="8" height="8" fill="#0B0D10" />
          <rect x="8" y="8" width="8" height="8" fill="#F4F4F2" />
          <rect x="16" y="8" width="8" height="8" fill="#0B0D10" />
          <rect x="24" y="8" width="8" height="8" fill="#F4F4F2" />
        </g>

        {/* Point orange animé */}
        <g ref={carRef}>
          <circle r="6" fill="#FF7A00">
            <animateMotion
              dur="4s"
              repeatCount="indefinite"
              begin="2s"
              path="M90 300 L560 300 C640 300 680 260 650 215 C625 178 560 195 535 160 C510 125 560 90 520 60 C480 32 420 60 400 105 C382 145 330 150 290 120 C240 84 170 70 115 110 C60 150 30 190 35 240 C38 280 60 300 90 300 Z"
            />
          </circle>
        </g>
      </svg>

      {/* Voiture qui traverse */}
      <div className="absolute inset-0 pointer-events-none overflow-hidden">
        <div className="car-animation absolute top-1/2 -translate-y-1/2">
          <svg viewBox="0 0 400 110" className="w-32 h-auto">
            <path d="M8 82 L14 66 C40 58 80 54 120 52 C150 28 190 18 225 20 C262 22 285 38 300 48 L372 52 L372 30 L392 30 L392 84 L338 84 A26 26 0 0 0 286 84 L122 84 A26 26 0 0 0 70 84 Z" fill="#F4F4F2"/>
            <path d="M232 20 L364 34 L364 52 L300 48 C285 38 262 22 232 20 Z" fill="#FF7A00"/>
            <path d="M140 50 C162 32 188 25 214 26 L222 46 Z" fill="#15191F"/>
            <path d="M20 72 L66 70 M126 74 L282 74" stroke="#FF7A00" strokeWidth="5"/>
            <g fill="#15191F" stroke="#8A929C" strokeWidth="5">
              <circle cx="96" cy="84" r="20"/>
              <circle cx="312" cy="84" r="20"/>
            </g>
          </svg>
        </div>
      </div>

      <style>{`
        @keyframes drawPath {
          to {
            stroke-dashoffset: 0;
          }
        }

        @keyframes moveAlongPath {
          0% {
            offset-distance: 0%;
          }
          100% {
            offset-distance: 100%;
          }
        }

        .car-animation {
          animation: carCross 3s ease-out 5s forwards;
          right: -200px;
        }

        @keyframes carCross {
          0% {
            transform: translateX(0) translateY(-50%);
            opacity: 1;
          }
          70% {
            transform: translateX(-100vw) translateY(-50%);
            opacity: 1;
          }
          100% {
            transform: translateX(-100vw) translateY(-50%);
            opacity: 0;
          }
        }

        @media (prefers-reduced-motion: reduce) {
          .car-animation {
            animation: none;
            opacity: 0;
          }
        }
      `}</style>
    </div>
  );
}