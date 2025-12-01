import { useState } from "react";
import { useRef, useEffect } from "react";
import {
  InputGroup,
  InputGroupAddon,
  InputGroupButton, 
  InputGroupTextarea,
} from "@/components/ui/input-group";
import { ArrowUp, Plus } from "lucide-react";

const pulseAnim = "animate-[pulse_1.8s_ease-in-out_infinite]";

export default function ChatInput({ onSend, onUpload }) {
  const [text, setText] = useState("");

  const textareaRef = useRef(null);
  const fileInputRef = useRef(null);

  useEffect(() => {
    if (!textareaRef.current) return;
    textareaRef.current.style.height = "auto";
    textareaRef.current.style.height = textareaRef.current.scrollHeight + "px";
  }, [text]);

  const send = () => {
    if (!text.trim()) return;
    onSend(text);
    setText("");
  };

  return (
    <div className="w-full p-4 bg-transparent transition-all duration-300 relative">
      <div className="max-w-3xl mx-auto px-2">
        <div
          className={`
            relative rounded-xl transition-all duration-300
            bg-black/70 border border-white/10
            group
            ${text.length > 0 ? "translate-y-[-6px]" : "translate-y-0"}
            focus-within:translate-y-[-6px]
          `}
        >
          <div
            className="
              absolute inset-0 rounded-xl pointer-events-none
              ring-1 ring-white/5 shadow-[0_0_20px_rgba(0,0,0,0.45)]
              transition-all duration-300
            "
          ></div>
          <InputGroup>
            <InputGroupTextarea
              ref={textareaRef}
              placeholder="Type your message..."
              value={text}
              onChange={(e) => setText(e.target.value)}
              onKeyDown={(e) => e.key === "Enter" && send()}
              className="text-white placeholder:text-neutral-500 resize-none overflow-hidden bg-black/70 transition-all duration-200 focus:ring-0 rounded-lg px-2 py-2 placeholder:text-neutral-500"
            />
            
            <input
              type="file"
              accept="application/pdf"
              ref={fileInputRef}
              className="hidden"
              onChange={(e) => {
                if (e.target.files && e.target.files[0] && onUpload) {
                  onUpload(e.target.files[0]);
                }
              }}
            />

            <InputGroupAddon align="block-end">
              <InputGroupButton
                variant="outline"
                className="rounded-full bg-white/5 hover:bg-white/10 transition-all duration-150"
                size="icon-sm"
                onClick={() => {
                  if (fileInputRef.current) fileInputRef.current.click();
                }} 
              >
                <Plus className="h-4 w-4" />
              </InputGroupButton>

              
            </InputGroupAddon>
          </InputGroup>
          <InputGroupButton
            variant="outline"
            className={"absolute bottom-3 right-3 bg-white/10 hover:bg-white/20 active:bg-white/30 rounded-full p-2 transition-all duration-200 hover:scale-110 active:scale-95 shadow-xl shadow-black/50 backdrop-blur-md ring-1 ring-white/10 " + (text.trim() ? pulseAnim : "")}
            size="icon-lg"
            onClick={send}
          >
            <ArrowUp className="h-4 w-4 text-white" />
          </InputGroupButton>
        </div>
      </div>
    </div>
  );
}
