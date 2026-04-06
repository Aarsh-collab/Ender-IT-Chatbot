import axios from "axios";

const BASE_URL = "http://127.0.0.1:8000";


// Chatbot message WITH session
export async function sendSessionMessage(sessionId, message) {
  try {
    const response = await axios.post(`${BASE_URL}/chat/${sessionId}`, {
      message
    });
    return response.data;
  } catch (error) {
    console.error("Chat API Error:", error.message);
    return { reply: "Server error." };
  }
}

// Create a new session and return its ID
export async function createSession() {
  try {
    const response = await axios.post(`${BASE_URL}/session`);
    return response.data.session_id;  
  } catch (error) {
    console.error("Session API Error:", error.message);
    return null;
  }
}

export async function uploadFile(sessionId, file) {
  try {
    const formData = new FormData();
    formData.append("file", file);

    const response = await axios.post(
      `${BASE_URL}/jobsearch/${sessionId}`,
      formData,
      {
        headers: {
          "Content-Type": "multipart/form-data",
        },
      }
    );

    return response.data;
  } catch (error) {
    console.error("Upload Error:", error.message);
    return { error: "File upload failed." };
  }
}