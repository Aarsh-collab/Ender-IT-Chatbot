export default function ChatMessage({ role, content }) {
  const isUser = role === "user";

  return (
    <div className={`w-full flex mb-4 ${isUser ? "justify-end" : "justify-start"}`}>
      
      {/* USER BUBBLE */}
      {isUser ? (
        <div className="max-w-[75%] px-4 py-2 bg-gray-600 text-white rounded-lg rounded-br-none text-sm">
          {content}
        </div>
      ) : (
        /* ASSISTANT PLAIN TEXT */
        <div className="max-w-[80%] text-gray-100 text-sm leading-relaxed px-1">
          {content}
        </div>
      )}

    </div>
  );
}