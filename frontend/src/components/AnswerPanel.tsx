import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import type { ChatResponse } from "../types";
import { ConfidenceFlag } from "./ConfidenceFlag";
import { CitationButton } from "./CitationButton";
import { SourceModal } from "./SourceModal";
import { SafetyCarBanner } from "./SafetyCarBanner";
import { AbstainedPanel } from "./AbstainedPanel";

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

  // Remplacer [S:id] par des numéros et extraire les citations utilisées
  const citationMap = new Map(response.citations.map((c) => [c.id, c]));
  const usedCitations: string[] = [];
  const processedAnswer = response.answer.replace(/\[S:([^\]]+)\]/g, (_, id) => {
    const citation = citationMap.get(id);
    if (citation) {
      usedCitations.push(id);
      return `[${usedCitations.length}]`;
    }
    return ""; // Marque inconnue = retirée
  });

  const selectedCitationData = selectedCitation
    ? citationMap.get(selectedCitation)
    : null;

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

      {/* Modal de fiche source */}
      {selectedCitationData && (
        <SourceModal
          citation={selectedCitationData}
          onClose={() => setSelectedCitation(null)}
        />
      )}
    </div>
  );
}