import { useState } from "react";
import { Menu, X } from "lucide-react";

const VEHICLES = ["Toutes", "Mistral M26", "Sirocco S25", "Libeccio L24"] as const;

const CATEGORIES = [
  { value: "Toutes", label: "Toutes" },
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
] as const;

interface SidebarProps {
  selectedVehicle: string;
  selectedCategory: string;
  onVehicleChange: (vehicle: string) => void;
  onCategoryChange: (category: string) => void;
  onNewConversation: () => void;
}

export function Sidebar({
  selectedVehicle,
  selectedCategory,
  onVehicleChange,
  onCategoryChange,
  onNewConversation,
}: SidebarProps) {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <>
      {/* Bouton menu mobile */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="lg:hidden fixed top-4 left-4 z-50 p-3 bg-[#15191F] border border-[#2A3038] rounded"
        aria-label="Ouvrir le menu"
      >
        {isOpen ? <X size={24} /> : <Menu size={24} />}
      </button>

      {/* Overlay mobile */}
      {isOpen && (
        <div
          className="lg:hidden fixed inset-0 bg-black/50 z-40"
          onClick={() => setIsOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`
          fixed lg:static inset-y-0 left-0 z-40
          w-64 bg-[#15191F] border-r border-[#2A3038]
          transform transition-transform duration-200
          ${isOpen ? "translate-x-0" : "-translate-x-full lg:translate-x-0"}
          flex flex-col
        `}
      >
        {/* En-tête */}
        <div className="p-6 border-b border-[#2A3038]">
          <h2 className="text-2xl text-[#F4F4F2]">LE STAND</h2>
        </div>

        {/* Bouton nouveau relais */}
        <div className="p-4">
          <button
            onClick={onNewConversation}
            className="w-full px-6 py-3 bg-[#FF7A00] text-black font-bold uppercase tracking-wide rounded hover:bg-[#FF8C1A] transition-colors min-h-[48px]"
            style={{
              clipPath: "polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px))",
            }}
          >
            NOUVEAU RELAIS
          </button>
        </div>

        {/* Véhicules */}
        <div className="p-4 border-t border-[#2A3038]">
          <h3 className="text-sm text-[#A7AFBA] uppercase tracking-wide mb-3">
            Véhicule
          </h3>
          <div className="space-y-2">
            {VEHICLES.map((vehicle) => (
              <button
                key={vehicle}
                onClick={() => onVehicleChange(vehicle)}
                className={`
                  w-full px-4 py-2 text-left rounded transition-colors min-h-[48px]
                  ${
                    selectedVehicle === vehicle
                      ? "bg-[#FF7A00] text-black font-bold"
                      : "bg-[#0B0D10] text-[#F4F4F2] hover:bg-[#2A3038]"
                  }
                `}
              >
                {vehicle}
              </button>
            ))}
          </div>
        </div>

        {/* Catégories */}
        <div className="p-4 border-t border-[#2A3038] flex-1 overflow-y-auto">
          <h3 className="text-sm text-[#A7AFBA] uppercase tracking-wide mb-3">
            Catégorie
          </h3>
          <div className="space-y-2">
            {CATEGORIES.map((category) => (
              <button
                key={category.value}
                onClick={() => onCategoryChange(category.value)}
                className={`
                  w-full px-4 py-2 text-left rounded transition-colors min-h-[48px] text-sm
                  ${
                    selectedCategory === category.value
                      ? "bg-[#FF7A00] text-black font-bold"
                      : "bg-[#0B0D10] text-[#F4F4F2] hover:bg-[#2A3038]"
                  }
                `}
              >
                {category.label}
              </button>
            ))}
          </div>
        </div>

        {/* Pied de page */}
        <div className="p-4 border-t border-[#2A3038] text-xs text-[#A7AFBA]">
          Prototype étudiant, Hackathon ISEN 2026
        </div>
      </aside>
    </>
  );
}