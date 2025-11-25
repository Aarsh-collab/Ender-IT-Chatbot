import { useState, useRef, useEffect } from "react";
import { sendMessage } from "./api"

function App() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const endRef = useRef(null);
  const [sessionId, setSessionId] = useState(null);
  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  useEffect(() => {
    async function initSession() {
      const res = await fetch("http://127.0.0.1:8000/session", { method: "POST" });
      const data = await res.json();
      setSessionId(data.session_id);
    }
    initSession();
  }, []);
  const handleSend = async () => {
  if (!input.trim()) return;

  // Add user message
  setMessages((prev) => [...prev, { sender: "user", text: input }]);
  setInput("");

    try {
    const response = await sendMessage(sessionId, input);
    console.log("Backend response:", response);
    const botMessage = response.reply || "No reply received.";
    setMessages((prev) => [
      ...prev,
      { sender: "bot", text: botMessage },
    ]);
  } catch (error) {
    setMessages((prev) => [...prev,
      { sender: "bot", text: "Sorry, something went wrong." },
    ]);
  }
};

  return (
    <div className="fixed top-0 left-0 flex flex-col h-screen w-screen bg-black text-white">
      <header className="p-4 text-center font-semibold border-b border-gray-800">
        Ender-IT Chatbot
      </header>

      <main className="flex-1 flex flex-col overflow-y-auto overflow-x-hidden px-6 pb-4 space-y-3 justify-start">
        {messages.length === 0 ? (
          <div className="text-gray-500 text-sm text-center mt-auto">
            [Chat messages will appear here]
          </div>
        ) : (
          messages.map((msg, i) => (
            <div
              key={i}
              className={`flex ${
                msg.sender === "user" ? "justify-end" : "justify-start"
              }`}
            >
              <div
                className={`max-w-[80%] break-words ${
                  msg.sender === "user"
                    ? "bg-orange-400 text-white px-4 py-2 rounded-2xl rounded-br-none"
                    : "text-white"
                }`}
              >
                {msg.text}
              </div>
            </div>
          ))
        )}
        <div ref={endRef} />
      </main>

      <footer className="p-4 bg-black flex gap-2 border-t border-orange-400">
        <input
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && handleSend()}
          type="text"
          placeholder="Type your message..."
          className="flex-1 bg-neutral-900 text-white border border-gray-700 rounded-lg p-2 focus:outline-none"
        />
        <button
          onClick={handleSend}
          className="bg-orange-400 px-4 py-2 rounded-lg font-medium hover:bg-orange-400 transition"
        >
          Send
        </button>
      </footer>
    </div>
  );
}

export default App;