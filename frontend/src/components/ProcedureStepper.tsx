import { useState } from "react";
import { Dialog, DialogContent, DialogHeader, DialogTitle, DialogTrigger } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { ChevronLeft, ChevronRight, AlertTriangle } from "lucide-react";

interface ProcedureStepperProps {
  steps: string[];
}

export function ProcedureStepper({ steps }: ProcedureStepperProps) {
  const [currentStep, setCurrentStep] = useState(0);
  const [open, setOpen] = useState(false);

  if (steps.length < 3) return null;

  const progress = ((currentStep + 1) / steps.length) * 100;

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger asChild>
        <Button variant="outline" size="sm" className="mt-2">
          Mode pas à pas
        </Button>
      </DialogTrigger>
      <DialogContent className="max-w-2xl">
        <DialogHeader>
          <DialogTitle>Procédure ({currentStep + 1} / {steps.length})</DialogTitle>
        </DialogHeader>
        <div className="space-y-4">
          <div className="w-full bg-muted rounded-full h-2">
            <div
              className="bg-accent-brand h-2 rounded-full transition-all"
              style={{ width: `${progress}%` }}
            />
          </div>
          <div className="min-h-[200px] p-4 bg-muted rounded">
            {steps[currentStep].includes("ATTENTION") ? (
              <div className="flex gap-2 p-3 bg-red-50 border-l-4 border-red-600 rounded">
                <AlertTriangle className="h-5 w-5 text-red-600 flex-shrink-0 mt-0.5" />
                <div className="text-sm">{steps[currentStep]}</div>
              </div>
            ) : (
              <div className="text-sm whitespace-pre-wrap">{steps[currentStep]}</div>
            )}
          </div>
          <div className="flex justify-between">
            <Button
              variant="outline"
              size="sm"
              onClick={() => setCurrentStep((s) => Math.max(0, s - 1))}
              disabled={currentStep === 0}
            >
              <ChevronLeft className="h-4 w-4 mr-1" />
              Précédent
            </Button>
            <Button
              variant="outline"
              size="sm"
              onClick={() => setCurrentStep((s) => Math.min(steps.length - 1, s + 1))}
              disabled={currentStep === steps.length - 1}
            >
              Suivant
              <ChevronRight className="h-4 w-4 ml-1" />
            </Button>
          </div>
        </div>
      </DialogContent>
    </Dialog>
  );
}