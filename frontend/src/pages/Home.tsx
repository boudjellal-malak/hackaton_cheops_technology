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
    <div className="min-h-screen bg-[#0B0D10]">
      {/* Bande à damier en haut */}
      <div className="h-2 bg-[repeating-linear-gradient(90deg,#F4F4F2_0px,#F4F4F2_10px,#0B0D10_10px,#0B0D10_20px)]" />

      <div className="max-w-7xl mx-auto px-4 py-12 lg:py-20">
        {/* Titre principal */}
        <div className="text-center mb-12">
          <h1 className="text-6xl lg:text-8xl text-[#F4F4F2] mb-4 leading-none">
            PRÊT AU DÉPART ?
          </h1>
          <p className="text-xl text-[#A7AFBA] max-w-2xl mx-auto">
            Posez votre question. La réponse vient de la documentation de l'écurie.
          </p>
        </div>

        {/* Circuit */}
        <div className="mb-16">
          <Circuit />
        </div>

        {/* Questions suggérées */}
        <div className="mb-12">
          <h2 className="text-3xl text-[#F4F4F2] mb-6 text-center">
            QUESTIONS RAPIDES
          </h2>
          <div className="grid gap-4 max-w-4xl mx-auto">
            {QUESTIONS.map((question, index) => (
              <button
                key={index}
                onClick={() => handleQuestionClick(question)}
                className="group relative bg-[#15191F] border border-[#2A3038] rounded p-6 text-left hover:border-[#FF7A00] transition-colors min-h-[48px]"
              >
                <div className="flex items-start gap-4">
                  <div className="flex-shrink-0 w-12 h-12 bg-[#FF7A00] text-black font-bold text-xl flex items-center justify-center rounded"
                    style={{
                      clipPath: "polygon(0 0, calc(100% - 6px) 0, 100% 6px, 100% 100%, 6px 100%, 0 calc(100% - 6px))",
                    }}
                  >
                    {index + 1}
                  </div>
                  <p className="text-lg text-[#F4F4F2] group-hover:text-[#FF7A00] transition-colors pt-2">
                    {question}
                  </p>
                </div>
              </button>
            ))}
          </div>
        </div>

        {/* Champ de saisie */}
        <div className="max-w-3xl mx-auto">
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