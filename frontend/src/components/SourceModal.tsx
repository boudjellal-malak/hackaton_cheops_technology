import { useEffect } from "react";
import { X, ExternalLink, FileText, Image as ImageIcon } from "lucide-react";
import type { Citation } from "../types";
import { fileUrl } from "../api";

interface SourceModalProps {
  citation: Citation;
  onClose: () => void;
}

export function SourceModal({ citation, onClose }: SourceModalProps) {
  useEffect(() => {
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        onClose();
      }
    };

    window.addEventListener("keydown", handleEscape);
    return () => window.removeEventListener("keydown", handleEscape);
  }, [onClose]);

  const handleBackdropClick = (e: React.MouseEvent) => {
    if (e.target === e.currentTarget) {
      onClose();
    }
  };

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/70"
      onClick={handleBackdropClick}
      role="dialog"
      aria-modal="true"
      aria-labelledby="source-modal-title"
    >
      <div className="bg-[#15191F] border border-[#2A3038] rounded-lg max-w-2xl w-full max-h-[90vh] overflow-y-auto">
        {/* En-tête */}
        <div className="flex items-center justify-between px-6 py-4 border-b border-[#2A3038] bg-[#0B0D10]">
          <div className="flex items-center gap-3">
            {citation.is_image ? (
              <ImageIcon className="text-[#FF7A00]" size={24} />
            ) : (
              <FileText className="text-[#FF7A00]" size={24} />
            )}
            <h2
              id="source-modal-title"
              className="font-['Barlow_Condensed'] font-bold italic uppercase tracking-wider text-[#F4F4F2] text-2xl"
            >
              Fiche Source
            </h2>
          </div>
          <button
            onClick={onClose}
            className="p-2 hover:bg-[#2A3038] rounded transition-colors"
            aria-label="Fermer"
          >
            <X size={24} />
          </button>
        </div>

        {/* Contenu */}
        <div className="px-6 py-5 space-y-5">
          {/* Référence */}
          {citation.doc_ref && (
            <div>
              <h3 className="text-sm text-[#A7AFBA] uppercase tracking-wide mb-2">
                Référence
              </h3>
              <p className="text-[#F4F4F2] font-mono text-base">
                {citation.doc_ref}
              </p>
            </div>
          )}

          {/* Titre */}
          <div>
            <h3 className="text-sm text-[#A7AFBA] uppercase tracking-wide mb-2">
              Titre
            </h3>
            <p className="text-[#F4F4F2] text-base">{citation.title}</p>
          </div>

          {/* Fichier */}
          <div>
            <h3 className="text-sm text-[#A7AFBA] uppercase tracking-wide mb-2">
              Fichier
            </h3>
            <p className="text-[#F4F4F2] font-mono text-base">{citation.file}</p>
          </div>

          {/* Extrait */}
          <div>
            <h3 className="text-sm text-[#A7AFBA] uppercase tracking-wide mb-2">
              Extrait
            </h3>
            <div className="bg-[#0B0D10] border border-[#2A3038] rounded px-4 py-3">
              <p className="text-[#F4F4F2] text-base leading-relaxed">
                {citation.excerpt}
              </p>
            </div>
          </div>

          {/* Image si is_image */}
          {citation.is_image && (
            <div>
              <h3 className="text-sm text-[#A7AFBA] uppercase tracking-wide mb-2">
                Aperçu
              </h3>
              <div className="bg-[#0B0D10] border border-[#2A3038] rounded p-4 flex items-center justify-center min-h-[200px]">
                <img
                  src={fileUrl(citation.url)}
                  alt={citation.title}
                  className="max-w-full max-h-[400px] object-contain"
                />
              </div>
            </div>
          )}

          {/* Bouton ouvrir le document */}
          <div className="pt-2">
            <a
              href={fileUrl(citation.url)}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center gap-2 px-6 py-3 bg-[#FF7A00] text-black font-bold uppercase tracking-wide rounded hover:bg-[#FF8C1A] transition-colors min-h-[48px]"
              style={{
                clipPath:
                  "polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px))",
              }}
            >
              <ExternalLink size={18} />
              Ouvrir le document
            </a>
          </div>
        </div>
      </div>
    </div>
  );
}