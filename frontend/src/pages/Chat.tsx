import { useEffect, useRef, useState } from "react";
import { chat, newId } from "../api";
import type { Message } from "../types";
import { AnswerPanel } from "../components/AnswerPanel";
import { StartLights } from "../components/StartLights";
import { Send, RotateCcw } from "lucide-react";

interface ChatProps {
  initialQuestion: string;
  vehicle: string;
  category: string;
}

export function Chat({ initialQuestion, vehicle, category }: ChatProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [threadId] = useState(() => newId());
  const bottomRef = useRef<HTMLDivElement>(null);
  const lastQuestion = useRef("");

  const sendMessage = async (question: string) => {
    if (!question.trim() || loading) return;

    lastQuestion.current = question;
    const userMessage: Message = {
      id: newId(),
      role: "user",
      text: question,
    };

    setMessages((prev) => [...prev, userMessage]);
    setInput("");
    setLoading(true);

    try {
      const response = await chat(question, threadId, vehicle, category);
      const assistantMessage: Message = {
        id: newId(),
        role: "assistant",
        text: response.answer,
        response,
      };
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err) {
      const errorMessage: Message = {
        id: newId(),
        role: "assistant",
        text: err instanceof Error ? err.message : "Erreur inconnue",
        error: true,
      };
      setMessages((prev) => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const handleRetry = () => {
    if (lastQuestion.current) {
      sendMessage(lastQuestion.current);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    sendMessage(input);
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage(input);
    }
  };

  // Défilement automatique
  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, loading]);

  // Envoyer la question initiale
  useEffect(() => {
    if (initialQuestion && messages.length === 0) {
      sendMessage(initialQuestion);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  return (
    <div className="flex flex-col h-screen bg-[#0B0D10]">
      {/* Bande à damier */}
      <div className="h-2 bg-[repeating-linear-gradient(90deg,#F4F4F2_0px,#F4F4F2_10px,#0B0D10_10px,#0B0D10_20px)] flex-shrink-0" />

      {/* Zone des messages */}
      <div className="flex-1 overflow-y-auto px-4 py-6">
        <div className="max-w-3xl mx-auto space-y-6">
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex ${msg.role === "user" ? "justify-end" : "justify-start"}`}
            >
              {msg.role === "user" ? (
                <div className="bg-[#FF7A00] text-black px-5 py-3 rounded-lg max-w-[85%] text-base font-medium">
                  {msg.text}
                </div>
              ) : msg.error ? (
                <div className="bg-[#15191F] border border-[#EF4444] rounded-lg px-5 py-4 max-w-[85%]">
                  <p className="text-[#EF4444] font-bold mb-3">{msg.text}</p>
                  <button
                    onClick={handleRetry}
                    className="flex items-center gap-2 px-5 py-3 bg-[#FF7A00] text-black font-bold uppercase tracking-wide rounded hover:bg-[#FF8C1A] transition-colors min-h-[48px]"
                    style={{
                      clipPath:
                        "polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px))",
                    }}
                  >
                    <RotateCcw size={18} />
                    Réessayer
                  </button>
                </div>
              ) : msg.response ? (
                <div className="w-full max-w-[90%]">
                  <AnswerPanel response={msg.response} />
                </div>
              ) : null}
            </div>
          ))}

          {loading && (
            <div className="flex justify-start">
              <StartLights />
            </div>
          )}

          <div ref={bottomRef} />
        </div>
      </div>

      {/* Zone de saisie */}
      <div className="border-t border-[#2A3038] bg-[#15191F] px-4 py-4 flex-shrink-0">
        <form
          onSubmit={handleSubmit}
          className="max-w-3xl mx-auto flex gap-3 items-end"
        >
          <textarea
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="Posez votre question… (Entrée pour envoyer, Maj+Entrée pour un saut de ligne)"
            rows={2}
            disabled={loading}
            className="flex-1 px-4 py-3 bg-[#0B0D10] border border-[#2A3038] rounded text-[#F4F4F2] placeholder-[#A7AFBA] focus:outline-none focus:border-[#FF7A00] transition-colors resize-none disabled:opacity-50"
          />
          <button
            type="submit"
            disabled={loading || !input.trim()}
            className="px-6 py-3 bg-[#FF7A00] text-black font-bold uppercase tracking-wide rounded hover:bg-[#FF8C1A] transition-colors flex items-center gap-2 min-h-[48px] disabled:opacity-50 disabled:cursor-not-allowed"
            style={{
              clipPath:
                "polygon(0 0, calc(100% - 8px) 0, 100% 8px, 100% 100%, 8px 100%, 0 calc(100% - 8px))",
            }}
          >
            <Send size={18} />
            <span className="hidden sm:inline">Envoyer</span>
          </button>
        </form>
      </div>
    </div>
  );
}