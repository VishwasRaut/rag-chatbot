import { useState, useEffect } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";

const ChatWithFiles = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState("");
  const navigate = useNavigate();

  const token = localStorage.getItem("token");

  useEffect(() => {
    if (!token) {
      navigate("/login");
    }
  }, [token, navigate]);

  const handleSendMessage = async () => {
    if (!input.trim()) return;

    const userMsg = { sender: "user", text: input };
    setMessages((prev) => [...prev, userMsg]);

    try {
      const response = await axios.post(
        "http://localhost:5000/api/chat",
        { question: input }, // backend will fetch relevant docs from user's uploads
        {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      console.log("Response+++++++++++" + response);

      const botMsg = { sender: "bot", text: response.data.answer };
      console.log(botMsg);

      setMessages((prev) => [...prev, botMsg]);
    } catch (err) {
      console.error("Chat error:", err);

      let errorMsg = "❌ Something went wrong. Please try again.";

      // Axios returns backend errors here
      if (err.response?.data?.detail) {
        errorMsg = `⚠️ ${err.response.data.detail}`;
      }

      setMessages((prev) => [...prev, { sender: "bot", text: errorMsg }]);
    }

    setInput("");
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    navigate("/login");
  };

  return (
    <div className="min-h-screen flex flex-col items-center bg-gray-50 p-4">
      <div className="bg-white p-6 rounded-lg shadow-md w-full max-w-2xl flex flex-col">
        <h2 className="text-2xl font-bold mb-4">Chat with your files</h2>

        <div className="flex-1 overflow-y-auto border p-3 mb-4">
          {messages.map((msg, idx) => (
            <p
              key={idx}
              className={`mb-2 ${
                msg.sender === "user" ? "text-blue-600" : "text-green-600"
              }`}
            >
              <strong>{msg.sender}:</strong> {msg.text}
            </p>
          ))}
        </div>

        <div className="flex gap-2">
          <input
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleSendMessage()}
            className="flex-1 border px-3 py-2 rounded"
            placeholder="Ask something about your uploaded files..."
          />
          <button
            onClick={handleSendMessage}
            className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700"
          >
            Send
          </button>
        </div>

        <button
          onClick={handleLogout}
          className="mt-4 bg-red-600 text-white px-4 py-2 rounded hover:bg-red-700"
        >
          Logout
        </button>
      </div>
    </div>
  );
};

export default ChatWithFiles;
