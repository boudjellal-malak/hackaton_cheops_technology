import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { ExternalLink } from "lucide-react";
import type { Citation } from "@/lib/types";

interface SourceDialogProps {
  citation: Citation | null;
  open: boolean;
  onOpenChange: (open: boolean) => void;
}

export function SourceDialog({ citation, open, onOpenChange }: SourceDialogProps) {
  if (!citation) return null;

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-2xl">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2">
            {citation.doc_ref && <span className="font-mono text-sm">{citation.doc_ref}</span>}
            <span>{citation.title}</span>
          </DialogTitle>
        </DialogHeader>
        <div className="space-y-4">
          <div className="text-sm text-muted-foreground">
            <span className="font-mono">{citation.file}</span>
          </div>
          {citation.is_image ? (
            <img src={citation.url} alt={citation.title} className="w-full rounded border" />
          ) : (
            <pre className="bg-muted p-3 rounded text-xs overflow-x-auto whitespace-pre-wrap">
              {citation.excerpt}
            </pre>
          )}
          <Button asChild variant="outline" size="sm">
            <a href={citation.url} target="_blank" rel="noopener noreferrer">
              Ouvrir le document
              <ExternalLink className="ml-2 h-3 w-3" />
            </a>
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}