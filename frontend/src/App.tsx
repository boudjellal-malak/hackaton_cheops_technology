import { useState } from "react";
import { Toaster } from "sonner";
import { Sidebar } from "./components/Sidebar";
import { ChatView } from "./components/ChatView";

function App() {
  const [threadId, setThreadId] = useState<string>(() => {
    const saved = localStorage.getItem("ecr_thread");
    if (saved) return saved;
    const newId = crypto.randomUUID();
    localStorage.setItem("ecr_thread", newId);
    return newId;
  });

  const [vehicle, setVehicle] = useState<string | null>(null);
  const [category, setCategory] = useState<string | null>(null);

  const handleNewConversation = () => {
    const newId = crypto.randomUUID();
    localStorage.setItem("ecr_thread", newId);
    setThreadId(newId);
    window.location.reload();
  };

  return (
    <div className="flex h-screen">
      <Sidebar
        onNewConversation={handleNewConversation}
        vehicle={vehicle}
        category={category}
        onVehicleChange={setVehicle}
        onCategoryChange={setCategory}
      />
      <div className="flex-1">
        <ChatView threadId={threadId} vehicle={vehicle} category={category} />
      </div>
      <Toaster />
    </div>
  );
}

export default App;
