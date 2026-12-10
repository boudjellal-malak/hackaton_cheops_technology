import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { Plus } from "lucide-react";
import { getFilters, getHealth } from "@/lib/api";
import type { Filters, Health } from "@/lib/types";

interface SidebarProps {
  onNewConversation: () => void;
  vehicle: string | null;
  category: string | null;
  onVehicleChange: (vehicle: string | null) => void;
  onCategoryChange: (category: string | null) => void;
}

export function Sidebar({
  onNewConversation,
  vehicle,
  category,
  onVehicleChange,
  onCategoryChange,
}: SidebarProps) {
  const [filters, setFilters] = useState<Filters>({ vehicles: [], categories: [] });
  const [health, setHealth] = useState<Health | null>(null);

  useEffect(() => {
    getFilters().then(setFilters).catch(console.error);
    getHealth().then(setHealth).catch(console.error);
  }, []);

  return (
    <div className="w-72 bg-slate-900 text-white p-4 flex flex-col h-full">
      <div className="mb-6">
        <h1 className="text-xl font-bold mb-4">ECR Assistant</h1>
        <Button
          onClick={onNewConversation}
          className="w-full bg-accent-brand hover:bg-accent-brand/90 text-white"
        >
          <Plus className="mr-2 h-4 w-4" />
          Nouvelle conversation
        </Button>
      </div>

      <div className="space-y-4 flex-1">
        <div>
          <label className="text-sm text-slate-300 mb-2 block">Véhicule</label>
          <Select value={vehicle || "all"} onValueChange={(v) => onVehicleChange(v === "all" ? null : v)}>
            <SelectTrigger className="bg-slate-800 border-slate-700 text-white">
              <SelectValue placeholder="Toutes" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">Toutes</SelectItem>
              {filters.vehicles.map((v) => (
                <SelectItem key={v} value={v}>
                  {v}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>

        <div>
          <label className="text-sm text-slate-300 mb-2 block">Catégorie</label>
          <Select value={category || "all"} onValueChange={(v) => onCategoryChange(v === "all" ? null : v)}>
            <SelectTrigger className="bg-slate-800 border-slate-700 text-white">
              <SelectValue placeholder="Toutes" />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">Toutes</SelectItem>
              {filters.categories.map((c) => (
                <SelectItem key={c} value={c}>
                  {c}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
        </div>
      </div>

      {health && (
        <div className="text-xs text-slate-400 pt-4 border-t border-slate-800">
          {health.n_docs} documents indexés · {health.llm}
        </div>
      )}
    </div>
  );
}