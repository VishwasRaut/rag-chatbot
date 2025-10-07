// api/routes/protected.js
const express = require("express");
const router = express.Router();
const dotenv = require("dotenv");
const axios = require("axios");
const FormData = require("form-data");
const multer = require("multer");
const fs = require("fs");
// api/routes/protected.js
const { authenticate, authorize } = require("../middlewares/authMiddleware");
// temp folder
dotenv.config();

const upload = multer({ dest: "uploads/" }); // temp storage
const FASTAPI_URL = process.env.FASTAPI_URL;

// upload.array("files", 10) // up to 10 files

// 🧠 Chat endpoint (POST /api/chat)
router.post("/chat", authenticate, async (req, res) => {
    try {
        const response = await axios.post(`${FASTAPI_URL}/chat`, req.body, {
            headers: {
                Authorization: req.headers["authorization"],
            },
        });
        res.status(response.status).json(response.data);
    } catch (err) {
        console.error("Chat error:", err.response?.data || err.message);
        res.status(500).json({ error: "Chat failed" });
    }
});

// 📄 Upload endpoint (POST /api/upload)
router.post("/upload", authenticate, upload.array("files"), async (req, res) => {
    try {
        const form = new FormData();

        // Append each file to form-data
        req.files.forEach(file => {
            form.append("files", fs.createReadStream(file.path), file.originalname);
        });

        // Send to FastAPI with auth header
        const response = await axios.post(`${FASTAPI_URL}/upload`, form, {
            headers: {
                ...form.getHeaders(),
                Authorization: req.headers["authorization"],
            },
        });

        // Clean up temp files
        req.files.forEach(file => fs.unlinkSync(file.path));

        res.status(response.status).json(response.data);
    } catch (err) {
        console.error("Upload error:", err.response?.data || err.message);
        res.status(500).json({ error: "Upload failed" });
    }
});

// 📁 Documents endpoint (GET /api/documents/:user_id)
router.get("/documents", authenticate, async (req, res) => {
    try {
       // const userId = req.user.sub;  // Extract user ID from JWT
       // console.log("userId: " , userId);

        const response = await axios.get(`${FASTAPI_URL}/documents`, {
            headers: {
                Authorization: req.headers["authorization"],
            },
        });

        res.status(response.status).json(response.data);
    } catch (err) {
        console.error("Documents error:", err.response?.data || err.message);
        res.status(500).json({ error: "Failed to get documents" });
    }
});

// 🕓 Chat History (GET /api/history/:user_id)
router.get("/history", authenticate, async (req, res) => {
    try {
        const response = await axios.get(`${FASTAPI_URL}/history`, {
            headers: {
                Authorization: req.headers["authorization"],
            },
        });
        res.status(response.status).json(response.data);
    } catch (err) {
        console.error("History error:", err.response?.data || err.message);
        res.status(500).json({ error: "Failed to get history" });
    }
});


// 🔁 Stream endpoint (POST /api/stream)
router.post("/stream", authenticate, async (req, res) => {
    if (!req.body || !req.body.question) {
        return res.status(400).json({ error: "Missing 'question' in request body" });
    }

    try {
        const response = await axios.post(`${FASTAPI_URL}/chat/stream`, req.body, {
            headers: {
                Authorization: req.headers["authorization"],
            },
            responseType: "stream"
        });

        response.data.pipe(res);
    } catch (err) {
        console.error("Stream error:", err.response?.data || err.message);
        res.status(500).json({ error: "Stream failed" });
    }
});


// 📊 Admin analytics (GET /api/admin/analytics)
router.get("/admin/analytics", authenticate, authorize("admin"), async (req, res) => {
    try {
        const response = await axios.get(`${FASTAPI_URL}/admin/analytics${req.url}`, {
            headers: {
                Authorization: req.headers["authorization"],
            },
        });
        res.status(response.status).json(response.data);
    } catch (err) {
        console.error("Admin Analytics error:", err.response?.data || err.message);
        res.status(500).json({ error: "Failed to fetch analytics" });
    }
});


module.exports = router;
