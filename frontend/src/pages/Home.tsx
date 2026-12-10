import { useState } from "react";
import { ArrowUp } from "lucide-react";

const QUESTIONS = [
  { display: "Couple de serrage des bougies, Sirocco", full: "Quel couple de serrage pour les bougies de la Sirocco ?" },
  { display: "Procédure de vidange, Mistral", full: "Procédure de vidange de la Mistral" },
  { display: "Pression des pneus, Monaco", full: "Quelle est la pression des pneus pour Monaco ?" },
];

const VEHICLES = ["Toutes les voitures", "Mistral M26", "Sirocco S25", "Libeccio L24"];

const CATEGORIES = [
  { value: "Toutes", label: "Toutes les catégories" },
  { value: "spec", label: "Spécifications" },
  { value: "workshop_procedure", label: "Procédure atelier" },
  { value: "pit_procedure", label: "Procédure stand" },
  { value: "setup", label: "Réglages" },
  { value: "safety", label: "Sécurité" },
  { value: "telemetry", label: "Télémétrie" },
  { value: "session_report", label: "Rapport de session" },
  { value: "regulation", label: "Réglementation" },
  { value: "supplier", label: "Fournisseur" },
  { value: "note", label: "Note" },
];

interface HomeProps {
  onSubmit: (question: string) => void;
  selectedVehicle: string;
  selectedCategory: string;
  onVehicleChange: (vehicle: string) => void;
  onCategoryChange: (category: string) => void;
}

export function Home({ onSubmit, selectedVehicle, selectedCategory, onVehicleChange, onCategoryChange }: HomeProps) {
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
        <div className="flex gap-8">
          <select
            value={selectedVehicle}
            onChange={(e) => onVehicleChange(e.target.value)}
            className="bg-transparent border-none text-[16px] text-[#A7AFBA] focus:outline-none cursor-pointer appearance-none pr-5 h-[40px]"
            style={{
              backgroundImage: `url("data:image/svg+xml,%3Csvg width='10' height='6' viewBox='0 0 10 6' fill='none' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M1 1L5 5L9 1' stroke='%23A7AFBA' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E")`,
              backgroundRepeat: 'no-repeat',
              backgroundPosition: 'right center',
            }}
          >
            {VEHICLES.map((vehicle) => (
              <option key={vehicle} value={vehicle === "Toutes les voitures" ? "Toutes" : vehicle} style={{ backgroundColor: "#15191F" }}>
                {vehicle}
              </option>
            ))}
          </select>
          <select
            value={selectedCategory}
            onChange={(e) => onCategoryChange(e.target.value)}
            className="bg-transparent border-none text-[16px] text-[#A7AFBA] focus:outline-none cursor-pointer appearance-none pr-5 h-[40px]"
            style={{
              backgroundImage: `url("data:image/svg+xml,%3Csvg width='10' height='6' viewBox='0 0 10 6' fill='none' xmlns='http://www.w3.org/2000/svg'%3E%3Cpath d='M1 1L5 5L9 1' stroke='%23A7AFBA' stroke-width='1.5' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E")`,
              backgroundRepeat: 'no-repeat',
              backgroundPosition: 'right center',
            }}
          >
            {CATEGORIES.map((category) => (
              <option key={category.value} value={category.value} style={{ backgroundColor: "#15191F" }}>
                {category.label}
              </option>
            ))}
          </select>
        </div>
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
                className="group flex items-center justify-between h-[60px] text-left border-t border-[#23282F] last:border-b hover:text-[#F4F4F2] transition-colors"
              >
                <span className="text-[17px] text-[#D5D9DE] group-hover:text-[#F4F4F2] transition-colors">
                  {question.display}
                </span>
                <span className="text-[#FF7A00] group-hover:translate-x-1 transition-transform">
                  →
                </span>
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* BAS : Barre de saisie */}
      <form onSubmit={handleSubmit} className="flex-shrink-0 flex items-center h-[64px] bg-[#15191F] rounded-[6px] px-5 gap-3">
        <input
          type="text"
          value={inputValue}
          onChange={(e) => setInputValue(e.target.value)}
          placeholder="Posez votre question…"
          className="flex-1 bg-transparent border-none text-[18px] text-[#F4F4F2] placeholder-[#A7AFBA] focus:outline-none focus:ring-1 focus:ring-[#FF7A00] rounded"
        />
        <button
          type="submit"
          aria-label="Envoyer"
          className="flex-shrink-0 w-[48px] h-[48px] bg-[#FF7A00] rounded-[4px] flex items-center justify-center hover:bg-[#FF8C1A] transition-colors"
        >
          <ArrowUp className="text-black" size={20} strokeWidth={2.5} />
        </button>
      </form>
    </div>
  );
}