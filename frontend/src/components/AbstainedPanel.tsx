import { HelpCircle } from "lucide-react";

export function AbstainedPanel() {
  return (
    <div className="bg-[#15191F] border border-[#2A3038] rounded px-5 py-4">
      <div className="flex items-start gap-3">
        <HelpCircle className="text-[#A7AFBA] flex-shrink-0 mt-1" size={24} />
        <div>
          <h3 className="font-['Barlow_Condensed'] font-bold italic uppercase tracking-wide text-[#A7AFBA] text-xl mb-2">
            Je ne sais pas
          </h3>
          <p className="text-[#A7AFBA] text-base leading-relaxed">
            Cette information n'est pas dans la documentation de l'écurie.
          </p>
        </div>
      </div>
    </div>
  );
}