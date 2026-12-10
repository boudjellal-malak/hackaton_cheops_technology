import { AlertTriangle } from "lucide-react";

export function SafetyCarBanner() {
  return (
    <div className="bg-[#FACC15] border-2 border-[#0B0D10] rounded px-4 py-3 flex items-center gap-3">
      <AlertTriangle className="text-[#0B0D10] flex-shrink-0" size={24} />
      <div>
        <p className="font-['Barlow_Condensed'] font-bold italic uppercase tracking-wide text-[#0B0D10] text-lg">
          Mode Safety Car
        </p>
        <p className="text-[#0B0D10] text-sm">
          IA indisponible, résultats de recherche bruts
        </p>
      </div>
    </div>
  );
}