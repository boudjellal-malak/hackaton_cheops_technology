import { FileText, Image as ImageIcon } from "lucide-react";
import type { Citation } from "../types";

interface CitationButtonProps {
  citation: Citation;
  index: number;
  onClick: () => void;
}

export function CitationButton({ citation, index, onClick }: CitationButtonProps) {
  return (
    <button
      onClick={onClick}
      className="inline-flex items-center gap-2 px-4 py-2 bg-[#0B0D10] border border-[#2A3038] rounded hover:border-[#FF7A00] transition-colors min-h-[48px] group"
      aria-label={`Ouvrir la source ${index + 1} : ${citation.title}`}
    >
      {citation.is_image ? (
        <ImageIcon size={16} className="text-[#A7AFBA] group-hover:text-[#FF7A00]" />
      ) : (
        <FileText size={16} className="text-[#A7AFBA] group-hover:text-[#FF7A00]" />
      )}
      <span className="text-sm text-[#A7AFBA] group-hover:text-[#F4F4F2] font-medium">
        [{index + 1}] {citation.doc_ref || citation.file}
      </span>
    </button>
  );
}