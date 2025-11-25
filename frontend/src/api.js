import axios from "axios";

const BASE_URL = "http://127.0.0.1:8000";

export async function sendMessage(message) {
  try {
    // Make a POST request to your FastAPI backend
    const response = await axios.post(`${BASE_URL}/chat`, { message });

    // Return whatever the backend sent
    return response.data;
  } catch (error) {
    console.error("Chat API Error:", error.message);
    return {
      reply: "Server error. Please try again later.",
      suggested_plan: null,
      confidence: null,
    };
  }
}x
export async function sendMessage(sessionId, message) {
  try {
    const response = await axios.post(`${BASE_URL}/chat${sessionId}`, {message});
  return response.data;
}