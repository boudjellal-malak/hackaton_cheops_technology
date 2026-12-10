import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Play } from "lucide-react";
import type { ChatResponse } from "../types";
import { ConfidenceFlag } from "./ConfidenceFlag";
import { CitationButton } from "./CitationButton";
import { SourceModal } from "./SourceModal";
import { SafetyCarBanner } from "./SafetyCarBanner";
import { AbstainedPanel } from "./AbstainedPanel";
import { GuidedProcedure } from "./GuidedProcedure";
import { extractSteps } from "../utils/procedure";

function RadioWaves() {
  return (
    <svg
      viewBox="0 0 24 24"
      className="w-5 h-5 text-[#FF7A00]"
      fill="none"
      stroke="currentColor"
      strokeWidth="2"
      strokeLinecap="round"
      aria-hidden="true"
    >
      <circle cx="12" cy="12" r="2" fill="currentColor" stroke="none" />
      <path d="M8.5 8.5a5 5 0 0 0 0 7" />
      <path d="M15.5 8.5a5 5 0 0 1 0 7" />
      <path d="M5.5 5.5a9 9 0 0 0 0 13" />
      <path d="M18.5 5.5a9 9 0 0 1 0 13" />
    </svg>
  );
}

interface AnswerPanelProps {
  response: ChatResponse;
}

export function AnswerPanel({ response }: AnswerPanelProps) {
  const [selectedCitation, setSelectedCitation] = useState<string | null>(null);
  const [showProcedure, setShowProcedure] = useState(false);

  // Remplacer [S:id] par des numéros et extraire les citations utilisées
  const citationMap = new Map(response.citations.map((c) => [c.id, c]));
  const usedCitations: string[] = [];
  const citationIndexMap = new Map<string, number>(); // Map citation ID to its display number
  const processedAnswer = response.answer.replace(/\[S:([^\]]+)\]/g, (_, id) => {
    const citation = citationMap.get(id);
    if (citation) {
      // Only add to usedCitations if we haven't seen this ID before
      if (!citationIndexMap.has(id)) {
        citationIndexMap.set(id, usedCitations.length + 1);
        usedCitations.push(id);
      }
      return `[${citationIndexMap.get(id)}]`;
    }
    return ""; // Marque inconnue = retirée
  });

  const selectedCitationData = selectedCitation
    ? citationMap.get(selectedCitation)
    : null;

  // Extraire les étapes pour la procédure guidée
  const steps = extractSteps(response.answer);
  const hasProcedure = steps.length >= 3;

  return (
    <div className="bg-[#15191F] border border-[#2A3038] rounded-lg overflow-hidden">
      {/* En-tête RADIO STAND */}
      <div className="flex items-center gap-2 px-4 py-3 border-b border-[#2A3038] bg-[#0B0D10]">
        <RadioWaves />
        <span className="font-['Barlow_Condensed'] font-bold italic uppercase tracking-wider text-[#FF7A00] text-lg">
          Radio Stand
        </span>
      </div>

      {/* Bandeau Safety Car si dégradé */}
      {response.degraded && (
        <div className="px-4 pt-4">
          <SafetyCarBanner />
        </div>
      )}

      {/* Panneau abstention */}
      {response.abstained && (
        <div className="px-4 pt-4">
          <AbstainedPanel />
        </div>
      )}

      {/* Corps de la réponse */}
      {!response.abstained && (
        <div className="px-5 py-4">
          <ReactMarkdown
            remarkPlugins={[remarkGfm]}
            components={{
              blockquote: ({ children }) => (
                <div className="border-l-4 border-[#EF4444] bg-[#EF4444]/10 px-4 py-3 my-3 rounded-r">
                  {children}
                </div>
              ),
              table: ({ children }) => (
                <div className="overflow-x-auto my-3">
                  <table className="min-w-full border border-[#2A3038] text-base">
                    {children}
                  </table>
                </div>
              ),
              th: ({ children }) => (
                <th className="border border-[#2A3038] bg-[#0B0D10] px-3 py-2 text-left font-bold">
                  {children}
                </th>
              ),
              td: ({ children }) => (
                <td className="border border-[#2A3038] px-3 py-2">{children}</td>
              ),
              p: ({ children }) => <p className="my-2 leading-relaxed">{children}</p>,
              ol: ({ children }) => (
                <ol className="list-decimal pl-6 my-2 space-y-1">{children}</ol>
              ),
              ul: ({ children }) => (
                <ul className="list-disc pl-6 my-2 space-y-1">{children}</ul>
              ),
            }}
          >
            {processedAnswer}
          </ReactMarkdown>
        </div>
      )}

      {/* Drapeau de confiance (sauf si abstained) */}
      {!response.abstained && (
        <div className="px-5 pb-4">
          <ConfidenceFlag confidence={response.confidence} />
        </div>
      )}

      {/* Boutons de citations */}
      {usedCitations.length > 0 && (
        <div className="px-5 pb-5 flex flex-wrap gap-2">
          {usedCitations.map((id, index) => {
            const citation = citationMap.get(id);
            if (!citation) return null;
            return (
              <CitationButton
                key={id}
                citation={citation}
                index={index}
                onClick={() => setSelectedCitation(id)}
              />
            );
          })}
        </div>
      )}

      {/* Bouton lancer la procédure */}
      {hasProcedure && !response.abstained && (
        <div className="px-5 pb-5">
          <button
            onClick={() => setShowProcedure(true)}
            className="w-full flex items-center justify-center gap-2 px-6 py-4 bg-[#FF7A00] text-black font-bold uppercase tracking-wide rounded hover:bg-[#FF8C1A] transition-colors min-h-[48px]"
            style={{
              clipPath:
                "polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px))",
            }}
          >
            <Play size={20} />
            Lancer la procédure
          </button>
        </div>
      )}

      {/* Modal de fiche source */}
      {selectedCitationData && (
        <SourceModal
          citation={selectedCitationData}
          onClose={() => setSelectedCitation(null)}
        />
      )}

      {/* Procédure guidée */}
      {showProcedure && (
        <GuidedProcedure
          steps={steps}
          onComplete={() => setShowProcedure(false)}
          onClose={() => setShowProcedure(false)}
        />
      )}
    </div>
  );
}