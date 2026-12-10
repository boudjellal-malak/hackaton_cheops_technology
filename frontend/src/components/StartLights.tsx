import { useEffect, useState } from "react";

export function StartLights() {
  const [lit, setLit] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setLit((prev) => (prev < 5 ? prev + 1 : prev));
    }, 450);
    return () => clearInterval(interval);
  }, []);

  return (
    <div className="flex flex-col items-center gap-4 p-6">
      <div
        className="flex gap-2 bg-[#15191F] border border-[#2A3038] rounded p-3"
        role="status"
        aria-label="Recherche en cours"
      >
        {[0, 1, 2, 3, 4].map((i) => (
          <div
            key={i}
            className="w-8 h-8 rounded-full border-2 border-[#2A3038] transition-colors duration-200"
            style={{
              backgroundColor: i < lit ? "#EF4444" : "#0B0D10",
              boxShadow: i < lit ? "0 0 12px rgba(239, 68, 68, 0.6)" : "none",
            }}
          />
        ))}
      </div>
      <p className="text-[#A7AFBA] text-base">
        Recherche dans la documentation…
      </p>
    </div>
  );
}