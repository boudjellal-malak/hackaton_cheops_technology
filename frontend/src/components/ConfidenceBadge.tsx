import { Badge } from "@/components/ui/badge";
import { Tooltip, TooltipContent, TooltipTrigger } from "@/components/ui/tooltip";
import type { ChatResponse } from "@/lib/types";

interface ConfidenceBadgeProps {
  confidence: ChatResponse["confidence"];
}

export function ConfidenceBadge({ confidence }: ConfidenceBadgeProps) {
  const config = {
    high: { label: "Confiance élevée", variant: "default" as const, color: "bg-green-600" },
    medium: { label: "Confiance moyenne", variant: "secondary" as const, color: "bg-amber-600" },
    low: { label: "Confiance faible", variant: "destructive" as const, color: "bg-red-600" },
  };

  const { label, variant, color } = config[confidence];

  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <Badge variant={variant} className={color}>
          {label}
        </Badge>
      </TooltipTrigger>
      <TooltipContent>
        <p className="text-xs">Basé sur l'autorité des sources et la vérification, pas une probabilité</p>
      </TooltipContent>
    </Tooltip>
  );
}