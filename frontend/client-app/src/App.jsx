import { useState, useEffect } from "react";
import ChatWindow from "./components/chat/ChatWindow";
import { createSession, sendSessionMessage } from "./api";

function App() {
  const [sessionId, setSessionId] = useState(null);

  // Create or restore session on load
  useEffect(() => {
    async function init() {
      const existingSession = localStorage.getItem("session_id");

      if (existingSession) {
        setSessionId(existingSession);
        return;
      }

      const sid = await createSession();
      localStorage.setItem("session_id", sid);
      setSessionId(sid);
    }

    init();
  }, []);

  return (

    
    <div className="w-screen min-h-screen relative overflow-y-auto overflow-x-hidden bg-[#0a0a0a] text-[#e5e5e5] flex items-center justify-center transition-all duration-700">

      {/* BACKGROUND SHAPES */}
      <div className="pointer-events-none absolute inset-0">
        {/* Soft radial glow */}
        <div className="absolute top-1/4 left-1/3 w-[600px] h-[600px] bg-[#1e3a8a33] rounded-full blur-[120px]"></div>

        {/* Orange glow */}
        <div className="absolute bottom-1/4 right-1/3 w-[500px] h-[500px] bg-[#ff7a1833] rounded-full blur-[120px]"></div>

        {/* Diagonal lines */}
        <div className="absolute top-0 left-0 w-full h-full opacity-[0.05]">
          <div className="absolute top-0 left-0 w-full h-[2px] bg-gradient-to-r from-transparent via-[#ffffff55] to-transparent rotate-2"></div>
          <div className="absolute bottom-0 right-0 w-full h-[2px] bg-gradient-to-r from-transparent via-[#ffffff55] to-transparent -rotate-2"></div>
          <div className="absolute top-1/3 left-0 w-full h-[2px] bg-gradient-to-r from-transparent via-[#ffffff33] to-transparent rotate-1"></div>
          <div className="absolute bottom-1/3 right-0 w-full h-[2px] bg-gradient-to-r from-transparent via-[#ffffff33] to-transparent -rotate-1"></div>
        </div>
      </div>

      {/* CHAT WINDOW */}
      <div className="w-full max-w-4xl h-[90vh] relative z-10 mt-10">
        {sessionId && (
          <ChatWindow
            sessionId={sessionId}
            sendMessageToBackend={(msg) => sendSessionMessage(sessionId, msg)}
          />
        )}
      </div>

    </div>
      

  );
}

export default App;
