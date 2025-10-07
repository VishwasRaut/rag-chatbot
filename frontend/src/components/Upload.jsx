import React, { useState } from "react";
import axios from "axios";
import { useNavigate } from "react-router-dom";

const Upload = () => {
  const [files, setFiles] = useState([]);
  const [status, setStatus] = useState("");
  const [uploading, setUploading] = useState(false);
  const navigate = useNavigate();

  const handleFileChange = (e) => {
    setFiles(Array.from(e.target.files));
  };

  const handleUpload = async () => {
    if (!files.length) {
      setStatus("❌ Please select at least one PDF");
      return;
    }

    const token = localStorage.getItem("token");
    if (!token) {
      setStatus("❌ No token found. Please login again.");
      navigate("/login");
      return;
    }

    const formData = new FormData();
    files.forEach((file) => {
      // Change "files" to whatever your backend expects
      formData.append("files", file);
    });

    try {
      setUploading(true);
      setStatus("Uploading...");

      const response = await axios.post(
        "http://localhost:5000/api/upload",
        formData,
        {
          headers: {
            Authorization: `Bearer ${token}`, // ✅ Correct casing
            "Content-Type": "multipart/form-data",
          },
        }
      );

      setStatus("✅ Upload successful!");
      console.log("Upload Response:", response.data);
      navigate("/chat"); // redirect to dashboard
    } catch (err) {
      console.error("Upload Error:", err);
      setStatus(
        `❌ Upload failed: ${err.response?.data?.detail || err.message}`
      );
    } finally {
      setUploading(false);
    }
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    navigate("/login");
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 p-4">
      <div className="bg-white p-8 rounded-lg shadow-md w-full max-w-md text-center">
        <h2 className="text-2xl font-bold mb-6">Upload your PDF</h2>

        <input
          type="file"
          accept=".pdf"
          multiple
          onChange={handleFileChange}
          className="mb-4 block w-full"
        />

        <button
          onClick={handleUpload}
          className="w-full bg-blue-600 text-white py-2 px-4 rounded hover:bg-blue-700 disabled:opacity-50"
          disabled={!files.length || uploading}
        >
          {uploading ? "Uploading..." : "Upload"}
        </button>

        <button
          onClick={handleLogout}
          className="w-full bg-red-600 text-white py-2 px-4 rounded hover:bg-red-700 mt-3"
        >
          Logout
        </button>

        {status && (
          <p
            className={`mt-4 text-sm ${
              status.startsWith("✅")
                ? "text-green-600"
                : status.startsWith("❌")
                ? "text-red-600"
                : "text-gray-600"
            }`}
          >
            {status}
          </p>
        )}
      </div>
    </div>
  );
};

export default Upload;
