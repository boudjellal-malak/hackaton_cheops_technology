import { useState } from "react";
import { Circuit } from "../components/Circuit";
import { Send } from "lucide-react";

const QUESTIONS = [
  "Quel couple de serrage pour les bougies de la Sirocco ?",
  "Procédure de vidange de la Mistral",
  "Quelle est la pression des pneus pour Monaco ?",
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

  const handleQuestionClick = (question: string) => {
    onSubmit(question);
  };

  return (
    <div className="h-[100dvh] overflow-hidden bg-[#0B0D10] flex flex-col">
      {/* Bande à damier en haut */}
      <div className="h-2 bg-[repeating-linear-gradient(90deg,#F4F4F2_0px,#F4F4F2_10px,#0B0D10_10px,#0B0D10_20px)] flex-shrink-0" />

      {/* Contenu principal */}
      <div className="flex-1 flex flex-col px-4 py-4 lg:py-6 overflow-hidden">
        {/* Titre principal */}
        <div className="text-center mb-4 flex-shrink-0">
          <h1 
            className="text-[#F4F4F2] leading-none mb-2"
            style={{ fontSize: "clamp(2.5rem, 5vw, 4.5rem)" }}
          >
            PRÊT AU DÉPART ?
          </h1>
          <p className="text-base lg:text-lg text-[#A7AFBA] max-w-2xl mx-auto">
            Posez votre question. La réponse vient de la documentation de l'écurie.
          </p>
        </div>

        {/* Zone centrale : 2 colonnes sur desktop, 1 colonne sur mobile */}
        <div className="flex-1 min-h-0 flex flex-col lg:flex-row gap-8 items-center justify-center mb-4 overflow-hidden">
          {/* GAUCHE : Circuit (55%) */}
          <div className="w-full lg:w-[55%] flex items-center justify-center">
            <Circuit />
          </div>

          {/* DROITE : Questions rapides (45%) */}
          <div className="w-full lg:w-[45%] flex flex-col gap-3">
            <h2 className="text-2xl lg:text-3xl text-[#F4F4F2] text-center mb-2">
              QUESTIONS RAPIDES
            </h2>
            {QUESTIONS.map((question, index) => (
              <button
                key={index}
                onClick={() => handleQuestionClick(question)}
                className="group relative bg-[#15191F] border border-[#2A3038] rounded px-4 py-3 text-left hover:border-[#FF7A00] transition-colors h-[64px] flex items-center gap-3"
              >
                <div 
                  className="flex-shrink-0 w-10 h-10 bg-[#FF7A00] text-black font-bold text-lg flex items-center justify-center rounded"
                  style={{
                    clipPath: "polygon(0 0, calc(100% - 5px) 0, 100% 5px, 100% 100%, 5px 100%, 0 calc(100% - 5px))",
                  }}
                >
                  {index + 1}
                </div>
                <p className="text-base text-[#F4F4F2] group-hover:text-[#FF7A00] transition-colors leading-tight">
                  {question}
                </p>
              </button>
            ))}
          </div>
        </div>

        {/* Champ de saisie en bas */}
        <div className="flex-shrink-0 mt-6">
          <form onSubmit={handleSubmit} className="flex gap-3">
            <input
              type="text"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              placeholder="Posez votre question..."
              className="flex-1 px-6 py-4 bg-[#15191F] border border-[#2A3038] rounded text-[#F4F4F2] placeholder-[#A7AFBA] focus:outline-none focus:border-[#FF7A00] transition-colors min-h-[48px]"
            />
            <button
              type="submit"
              className="px-8 py-4 bg-[#FF7A00] text-black font-bold uppercase tracking-wide rounded hover:bg-[#FF8C1A] transition-colors flex items-center gap-2 min-h-[48px]"
              style={{
                clipPath: "polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px))",
              }}
            >
              <Send size={20} />
              ENVOYER
            </button>
          </form>
        </div>
      </div>
    </div>
  );
}