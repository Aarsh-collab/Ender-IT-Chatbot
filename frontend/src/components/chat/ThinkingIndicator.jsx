export default function ThinkingIndicator() {
  return (
    <div className="flex items-center gap-2 pl-1">
      <div className="w-2 h-2 rounded-full bg-gray-400 animate-pulse"></div>
      <div className="w-2 h-2 rounded-full bg-gray-400 animate-pulse delay-150"></div>
      <div className="w-2 h-2 rounded-full bg-gray-400 animate-pulse delay-300"></div>
    </div>
  );
}