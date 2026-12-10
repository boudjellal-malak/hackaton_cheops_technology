import { useEffect, useRef, useState } from "react";
import { ChevronLeft, ChevronRight, Check, Flag } from "lucide-react";

interface GuidedProcedureProps {
  steps: string[];
  onComplete: () => void;
  onClose: () => void;
}

export function GuidedProcedure({ steps, onComplete, onClose }: GuidedProcedureProps) {
  const [currentStep, setCurrentStep] = useState(0);
  const [completed, setCompleted] = useState(false);
  const [isChecked, setIsChecked] = useState(false);
  const pathRef = useRef<SVGPathElement>(null);
  const dotRef = useRef<SVGCircleElement>(null);

  const totalSteps = steps.length;
  const isLastStep = currentStep === totalSteps - 1;

  // Animation du point sur le circuit
  useEffect(() => {
    const path = pathRef.current;
    const dot = dotRef.current;
    if (!path || !dot) return;

    const pathLength = path.getTotalLength();
    const progress = currentStep / (totalSteps - 1);
    const point = path.getPointAtLength(pathLength * progress);

    dot.setAttribute("cx", String(point.x));
    dot.setAttribute("cy", String(point.y));
  }, [currentStep, totalSteps]);

  const handleNext = () => {
    if (!isChecked) return;

    if (isLastStep) {
      setCompleted(true);
      setTimeout(() => {
        onComplete();
      }, 3000);
    } else {
      setCurrentStep((prev) => prev + 1);
      setIsChecked(false);
    }
  };

  const handlePrevious = () => {
    if (currentStep > 0) {
      setCurrentStep((prev) => prev - 1);
      setIsChecked(false);
    }
  };

  if (completed) {
    return (
      <div className="fixed inset-0 z-50 bg-[#0B0D10] flex items-center justify-center p-4">
        <div className="text-center space-y-8">
          {/* Drapeau à damier */}
          <div className="flex justify-center">
            <svg viewBox="0 0 100 60" className="w-32 h-20">
              <rect x="0" y="0" width="20" height="20" fill="#F4F4F2" />
              <rect x="20" y="0" width="20" height="20" fill="#0B0D10" />
              <rect x="40" y="0" width="20" height="20" fill="#F4F4F2" />
              <rect x="60" y="0" width="20" height="20" fill="#0B0D10" />
              <rect x="80" y="0" width="20" height="20" fill="#F4F4F2" />
              <rect x="0" y="20" width="20" height="20" fill="#0B0D10" />
              <rect x="20" y="20" width="20" height="20" fill="#F4F4F2" />
              <rect x="40" y="20" width="20" height="20" fill="#0B0D10" />
              <rect x="60" y="20" width="20" height="20" fill="#F4F4F2" />
              <rect x="80" y="20" width="20" height="20" fill="#0B0D10" />
              <rect x="0" y="40" width="20" height="20" fill="#F4F4F2" />
              <rect x="20" y="40" width="20" height="20" fill="#0B0D10" />
              <rect x="40" y="40" width="20" height="20" fill="#F4F4F2" />
              <rect x="60" y="40" width="20" height="20" fill="#0B0D10" />
              <rect x="80" y="40" width="20" height="20" fill="#F4F4F2" />
            </svg>
          </div>

          {/* Voiture qui franchit la ligne */}
          <div className="flex justify-center">
            <svg viewBox="0 0 400 110" className="w-48 h-auto car-finish">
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

          <h2 className="font-['Barlow_Condensed'] font-bold italic uppercase text-6xl text-[#22C55E]">
            Procédure terminée
          </h2>
        </div>

        <style>{`
          .car-finish {
            animation: carFinish 2s ease-out forwards;
          }

          @keyframes carFinish {
            0% {
              transform: translateX(-100px);
              opacity: 0;
            }
            50% {
              opacity: 1;
            }
            100% {
              transform: translateX(0);
              opacity: 1;
            }
          }

          @media (prefers-reduced-motion: reduce) {
            .car-finish {
              animation: none;
              opacity: 1;
            }
          }
        `}</style>
      </div>
    );
  }

  return (
    <div className="fixed inset-0 z-50 bg-[#0B0D10] flex flex-col">
      {/* En-tête */}
      <div className="bg-[#15191F] border-b border-[#2A3038] px-6 py-4 flex items-center justify-between">
        <div className="flex items-center gap-4">
          <Flag className="text-[#FF7A00]" size={28} />
          <h2 className="font-['Barlow_Condensed'] font-bold italic uppercase text-3xl text-[#F4F4F2]">
            Tour {currentStep + 1} / {totalSteps}
          </h2>
        </div>
        <button
          onClick={onClose}
          className="px-4 py-2 text-[#A7AFBA] hover:text-[#F4F4F2] transition-colors"
        >
          Fermer
        </button>
      </div>

      {/* Contenu principal */}
      <div className="flex-1 flex flex-col lg:flex-row gap-6 p-6 overflow-y-auto">
        {/* Circuit avec progression */}
        <div className="lg:w-1/2 flex items-center justify-center">
          <svg viewBox="0 0 700 350" className="w-full h-auto max-h-[400px]">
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
            
            {/* Point de progression */}
            <circle
              ref={dotRef}
              r="10"
              fill="#FF7A00"
              className="transition-all duration-500"
            />
          </svg>
        </div>

        {/* Étape actuelle */}
        <div className="lg:w-1/2 flex flex-col justify-center space-y-6">
          <div className="bg-[#15191F] border border-[#2A3038] rounded-lg p-8">
            <p className="text-[#F4F4F2] text-2xl lg:text-3xl leading-relaxed">
              {steps[currentStep]}
            </p>
          </div>

          {/* Case à cocher */}
          <label className="flex items-center gap-4 cursor-pointer group">
            <div className="relative">
              <input
                type="checkbox"
                checked={isChecked}
                onChange={(e) => setIsChecked(e.target.checked)}
                className="sr-only"
              />
              <div
                className={`w-12 h-12 border-2 rounded flex items-center justify-center transition-colors ${
                  isChecked
                    ? "bg-[#22C55E] border-[#22C55E]"
                    : "bg-[#15191F] border-[#2A3038] group-hover:border-[#FF7A00]"
                }`}
              >
                {isChecked && <Check className="text-black" size={28} strokeWidth={3} />}
              </div>
            </div>
            <span className="text-[#F4F4F2] text-xl font-medium">
              Étape terminée
            </span>
          </label>

          {/* Boutons de navigation */}
          <div className="flex gap-4">
            <button
              onClick={handlePrevious}
              disabled={currentStep === 0}
              className="flex-1 flex items-center justify-center gap-2 px-6 py-4 bg-[#15191F] border border-[#2A3038] text-[#F4F4F2] font-bold uppercase tracking-wide rounded hover:border-[#FF7A00] transition-colors min-h-[48px] disabled:opacity-50 disabled:cursor-not-allowed"
            >
              <ChevronLeft size={20} />
              Précédent
            </button>
            <button
              onClick={handleNext}
              disabled={!isChecked}
              className="flex-1 flex items-center justify-center gap-2 px-6 py-4 bg-[#FF7A00] text-black font-bold uppercase tracking-wide rounded hover:bg-[#FF8C1A] transition-colors min-h-[48px] disabled:opacity-50 disabled:cursor-not-allowed"
              style={{
                clipPath:
                  "polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px))",
              }}
            >
              {isLastStep ? "Terminer" : "Suivant"}
              <ChevronRight size={20} />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}