import { useState } from "react";
import { ArrowUp } from "lucide-react";

const QUESTIONS = [
  { display: "Couple de serrage des bougies, Sirocco", full: "Quel couple de serrage pour les bougies de la Sirocco ?" },
  { display: "Procédure de vidange, Mistral", full: "Procédure de vidange de la Mistral" },
  { display: "Pression des pneus, Monaco", full: "Quelle est la pression des pneus pour Monaco ?" },
];

interface HomeProps {
  onSubmit: (question: string) => void;
}

export function Home({ onSubmit }: HomeProps) {
  const [inputValue, setInputValue] = useState("");

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (inputValue.trim()) {
      onSubmit(inputValue.trim());
      setInputValue("");
    }
  };

  const handleQuestionClick = (fullQuestion: string) => {
    onSubmit(fullQuestion);
  };

  return (
    <div className="h-[100dvh] overflow-hidden bg-[#0B0D10] flex flex-col" style={{ padding: "28px 48px 32px" }}>
      {/* EN-TÊTE */}
      <div className="flex justify-between items-center flex-shrink-0 mb-6">
        <h1 className="font-['Barlow_Condensed'] font-bold italic uppercase text-[22px] text-[#F4F4F2]">
          ECR PIT ASSISTANT
        </h1>
      </div>

      {/* MILIEU */}
      <div className="flex-1 min-h-0 grid grid-cols-[minmax(0,1fr)_380px] gap-16 items-center">
        {/* GAUCHE : Circuit */}
        <div className="flex items-center justify-center h-full">
          <svg viewBox="20 30 660 290" fill="none" width="100%" className="max-h-full">
            <path
              d="M90 300 L560 300 C640 300 680 260 650 215 C625 178 560 195 535 160 C510 125 560 90 520 60 C480 32 420 60 400 105 C382 145 330 150 290 120 C240 84 170 70 115 110 C60 150 30 190 35 240 C38 280 60 300 90 300 Z"
              stroke="#59626E"
              strokeWidth="2.5"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
            <path d="M150 291v18" stroke="#F4F4F2" strokeWidth="2.5" strokeLinecap="round" />
            <circle r="6" fill="#FF7A00">
              <animateMotion
                dur="14s"
                repeatCount="indefinite"
                path="M90 300 L560 300 C640 300 680 260 650 215 C625 178 560 195 535 160 C510 125 560 90 520 60 C480 32 420 60 400 105 C382 145 330 150 290 120 C240 84 170 70 115 110 C60 150 30 190 35 240 C38 280 60 300 90 300 Z"
              />
            </circle>
          </svg>
        </div>

        {/* DROITE : Titre et questions */}
        <div className="flex flex-col">
          <h2 className="font-['Barlow_Condensed'] font-bold italic uppercase text-[46px] text-[#F4F4F2] leading-none mb-6">
            PRÊT AU DÉPART ?
          </h2>
          <div className="flex flex-col">
            {QUESTIONS.map((question, index) => (
              <button
                key={index}
                onClick={() => handleQuestionClick(question.full)}
                className="text-left px-4 py-3 mb-2 bg-[#15191F] border border-[#2A3038] rounded hover:border-[#FF7A00] hover:bg-[#1A1F26] transition-colors group"
              >
                <span className="text-[#A7AFBA] group-hover:text-[#F4F4F2] transition-colors">
                  {question.display}
                </span>
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* BAS : Input */}
      <div className="flex-shrink-0 mt-8">
        <form onSubmit={handleSubmit} className="relative">
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Posez votre question..."
            className="w-full px-6 py-4 pr-14 bg-[#15191F] border border-[#2A3038] rounded-lg text-[#F4F4F2] placeholder-[#59626E] focus:outline-none focus:border-[#FF7A00] transition-colors"
          />
          <button
            type="submit"
            disabled={!inputValue.trim()}
            className="absolute right-3 top-1/2 -translate-y-1/2 p-2 bg-[#FF7A00] text-black rounded hover:bg-[#FF8C1A] disabled:bg-[#2A3038] disabled:text-[#59626E] disabled:cursor-not-allowed transition-colors"
          >
            <ArrowUp size={20} />
          </button>
        </form>
      </div>
    </div>
  );
}
