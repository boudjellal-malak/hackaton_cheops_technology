import { useState } from "react";
import { Home } from "./pages/Home";
import { Chat } from "./pages/Chat";

function App() {
  const [currentPage, setCurrentPage] = useState<"home" | "chat">("home");
  const [currentQuestion, setCurrentQuestion] = useState("");

  const handleSubmit = (question: string) => {
    setCurrentQuestion(question);
    setCurrentPage("chat");
  };

  return (
    <div className="h-[100dvh] overflow-hidden bg-[#0B0D10]">
      <main className="h-full overflow-hidden">
        {currentPage === "home" && <Home onSubmit={handleSubmit} />}
        {currentPage === "chat" && <Chat initialQuestion={currentQuestion} />}
      </main>
    </div>
  );
}

export default App;
