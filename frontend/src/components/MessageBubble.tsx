import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Card } from "@/components/ui/card";
import { Info } from "lucide-react";
import { CitationChip } from "./CitationChip";
import { ConfidenceBadge } from "./ConfidenceBadge";
import { SourceDialog } from "./SourceDialog";
import { ProcedureStepper } from "./ProcedureStepper";
import type { ChatResponse } from "@/lib/types";

interface MessageBubbleProps {
  role: "user" | "assistant";
  content: string;
  chatResponse?: ChatResponse;
}

export function MessageBubble({ role, content, chatResponse }: MessageBubbleProps) {
  const [selectedCitation, setSelectedCitation] = useState<ChatResponse["citations"][0] | null>(null);
  const [dialogOpen, setDialogOpen] = useState(false);

  if (role === "user") {
    return (
      <div className="flex justify-end mb-4">
        <div className="bg-muted rounded-lg px-4 py-2 max-w-[80%]">
          <p className="text-sm">{content}</p>
        </div>
      </div>
    );
  }

  // Assistant message
  if (chatResponse?.abstained) {
    return (
      <div className="flex justify-start mb-4">
        <Card className="p-4 max-w-[80%] bg-muted/50">
          <div className="flex gap-2">
            <Info className="h-5 w-5 text-muted-foreground flex-shrink-0 mt-0.5" />
            <p className="text-sm">{content}</p>
          </div>
        </Card>
      </div>
    );
  }

  // Replace [S:xxxxxxxx] with citation links
  const citationMap = new Map(chatResponse?.citations.map((c, i) => [c.id, i + 1]) || []);
  let processedContent = content;
  citationMap.forEach((index, id) => {
    processedContent = processedContent.replace(
      new RegExp(`\\[S:${id}\\]`, "g"),
      `[${index}](#cite-${id})`
    );
  });

  // Extract ordered list for procedure stepper
  const listMatch = processedContent.match(/(?:^\d+\.\s+.+\n?)+/gm);
  const steps = listMatch
    ? listMatch[0].split("\n").filter((line) => line.trim()).map((line) => line.replace(/^\d+\.\s+/, ""))
    : [];

  return (
    <div className="flex justify-start mb-4">
      <Card className="p-4 max-w-[80%] space-y-3">
        <div className="prose prose-sm max-w-none">
          <ReactMarkdown
            remarkPlugins={[remarkGfm]}
            components={{
              a: ({ href, children }) => {
                if (href?.startsWith("#cite-")) {
                  const id = href.replace("#cite-", "");
                  const citation = chatResponse?.citations.find((c) => c.id === id);
                  const index = citationMap.get(id) || 0;
                  if (citation) {
                    return (
                      <CitationChip
                        citation={citation}
                        index={index}
                        onClick={() => {
                          setSelectedCitation(citation);
                          setDialogOpen(true);
                        }}
                      />
                    );
                  }
                }
                return <a href={href}>{children}</a>;
              },
              blockquote: ({ children }) => {
                const text = String(children);
                if (text.includes("ATTENTION")) {
                  return (
                    <div className="flex gap-2 p-3 bg-red-50 border-l-4 border-red-600 rounded my-2">
                      <Info className="h-5 w-5 text-red-600 flex-shrink-0 mt-0.5" />
                      <div className="text-sm">{children}</div>
                    </div>
                  );
                }
                return <blockquote className="border-l-4 border-muted pl-4 italic">{children}</blockquote>;
              },
            }}
          >
            {processedContent}
          </ReactMarkdown>
        </div>
        {steps.length >= 3 && <ProcedureStepper steps={steps} />}
        {chatResponse && (
          <div className="flex items-center gap-2 pt-2 border-t">
            <ConfidenceBadge confidence={chatResponse.confidence} />
            {chatResponse.citations.length > 0 && (
              <div className="flex gap-1 flex-wrap">
                {chatResponse.citations.map((citation) => (
                  <button
                    key={citation.id}
                    onClick={() => {
                      setSelectedCitation(citation);
                      setDialogOpen(true);
                    }}
                    className="text-xs text-muted-foreground hover:text-foreground transition-colors"
                  >
                    {citation.doc_ref || citation.title}
                  </button>
                ))}
              </div>
            )}
          </div>
        )}
      </Card>
      <SourceDialog
        citation={selectedCitation}
        open={dialogOpen}
        onOpenChange={setDialogOpen}
      />
    </div>
  );
}