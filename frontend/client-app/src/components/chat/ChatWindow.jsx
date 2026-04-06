import { useState, useRef, useEffect } from "react";
import ChatMessage from "./ChatMessage";
import ChatInput from "./ChatInput";
import ThinkingIndicator from "./ThinkingIndicator";
import { uploadFile } from "../../api";

export default function ChatWindow({ sessionId, sendMessageToBackend }) {
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  
  async function handleSend(userText) {
    if (!userText.trim()) return;

    // 1. Add user message
    setMessages((prev) => [...prev, { role: "user", content: userText }]);

    // 2. Show loading
    setLoading(true);

    try {
      // 3. Call backend
      const response = await sendMessageToBackend(userText);

      // 4. Add assistant response
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: response?.response?.message || response?.message || response?.reply || "…" },
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "Error contacting server." },
      ]);
    }

    // 5. End loading
    setLoading(false);
  }

  async function handleUpload(file) {
    if (!file) return;

    setMessages((prev) => [
      ...prev,
      { role: "user", content: "📄 Uploaded resume…" },
    ]);

    setLoading(true);

    try {
      const response = await uploadFile(sessionId, file);

      setMessages(prev => [
        ...prev,
        { role: "assistant", content: response?.response?.message || response?.message || "Resume processed." }
      ]);
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: "assistant", content: "Error uploading resume." },
      ]);
    }

    setLoading(false);
  }

  useEffect(() => {
    setTimeout(() => {
      messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
    }, 50);
  }, [messages, loading]);

  return (
    <div className="relative flex flex-col w-full h-full max-w-3xl mx-auto text-white">
      <div className="
        relative 
        w-full h-full 
        bg-[#0d0d0d]/95 
        border-x border-white/5 
        backdrop-blur-sm
      ">
        {/* TOP FADE */}
        <div className="pointer-events-none absolute top-0 left-0 w-full h-16 bg-gradient-to-b from-[#0d0d0d] to-transparent" />

        {/* BOTTOM FADE */}
        <div className="pointer-events-none absolute bottom-0 left-0 w-full h-24 bg-gradient-to-t from-[#0d0d0d] to-transparent" />

        {/* LEFT FADE */}
        <div className="pointer-events-none absolute left-0 top-0 h-full w-10 bg-gradient-to-r from-[#0d0d0d] to-transparent" />

        {/* RIGHT FADE */}
        <div className="pointer-events-none absolute right-0 top-0 h-full w-10 bg-gradient-to-l from-[#0d0d0d] to-transparent" />

        {/* TOP HEADER BAR */}
        <div className="w-full h-12 px-4 flex items-center justify-between bg-black/40 border-b border-white/10 backdrop-blur-md">
          <div className="text-sm font-medium text-white/80">EnderIT Chatbot • Candidate Assistant</div>
          <div className="text-xs text-white/40">v1.0</div>
        </div>

        <div className="pointer-events-none absolute top-0 left-0 w-full h-12 bg-gradient-to-b from-black/40 to-transparent" />

        {/* MESSAGES */}
        <div className="flex-1 flex flex-col gap-6 overflow-y-auto p-6 pb-48 scrollbar-thin scrollbar-thumb-white/10 scrollbar-track-transparent" style={{ height: "calc(100vh - 14rem)" }}>
          {messages.map((m, i) => (
            <ChatMessage key={i} role={m.role} content={m.content} />
          ))}

          {loading && (
          <ChatMessage
              role="assistant"
              content={<ThinkingIndicator />}
          />)}
          <div ref={messagesEndRef} />
        </div>

        {/* INPUT BAR */}
        <div className="w-full px-2 pb-4 fixed bottom-0 left-1/2 -translate-x-1/2 max-w-3xl">
          <ChatInput onSend={handleSend} onUpload={handleUpload} />
        </div>
      </div>
    </div>
  );
}