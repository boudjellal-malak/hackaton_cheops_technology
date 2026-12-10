import { useState } from "react";
import { Home } from "./pages/Home";
import { Chat } from "./pages/Chat";

function App() {
  const [selectedVehicle, setSelectedVehicle] = useState("Toutes");
  const [selectedCategory, setSelectedCategory] = useState("Toutes");
  const [currentPage, setCurrentPage] = useState<"home" | "chat">("home");
  const [currentQuestion, setCurrentQuestion] = useState("");

  const handleSubmit = (question: string) => {
    setCurrentQuestion(question);
    setCurrentPage("chat");
  };

  return (
    <div className="h-[100dvh] overflow-hidden bg-[#0B0D10]">
      <main className="h-full overflow-hidden">
        {currentPage === "home" && (
          <Home
            onSubmit={handleSubmit}
            selectedVehicle={selectedVehicle}
            selectedCategory={selectedCategory}
            onVehicleChange={setSelectedVehicle}
            onCategoryChange={setSelectedCategory}
          />
        )}
        {currentPage === "chat" && (
          <Chat
            initialQuestion={currentQuestion}
            vehicle={selectedVehicle}
            category={selectedCategory}
          />
        )}
      </main>
    </div>
  );
}

export default App;
