import { Badge } from "@/components/ui/badge";
import type { Citation } from "@/lib/types";

interface CitationChipProps {
  citation: Citation;
  index: number;
  onClick: () => void;
}

export function CitationChip({ index, onClick }: CitationChipProps) {
  return (
    <Badge
      variant="secondary"
      className="cursor-pointer text-xs px-1.5 py-0.5 hover:bg-accent-brand/20 transition-colors"
      onClick={onClick}
    >
      {index}
    </Badge>
  );
}