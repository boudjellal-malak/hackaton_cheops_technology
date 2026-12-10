import { useState } from "react";
import { Sidebar } from "./components/Sidebar";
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

  const handleNewConversation = () => {
    setCurrentQuestion("");
    setCurrentPage("home");
  };

  return (
    <div className="flex h-[100dvh] overflow-hidden bg-[#0B0D10]">
      <Sidebar
        selectedVehicle={selectedVehicle}
        selectedCategory={selectedCategory}
        onVehicleChange={setSelectedVehicle}
        onCategoryChange={setSelectedCategory}
        onNewConversation={handleNewConversation}
      />
      
      <main className="flex-1 lg:ml-0 overflow-hidden">
        {currentPage === "home" && <Home onSubmit={handleSubmit} />}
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
