// api/routes/chat.js
const express = require("express");
const router = express.Router();
const authenticate = require("../middlewares/authMiddleware");
const axios = require("axios");

const FASTAPI_URL = process.env.FASTAPI_URL;

router.post("/", authenticate, async (req, res) => {
    try {
        const { question, session_id } = req.body;
        const user_id = req.user.sub || req.user.id || req.user.email;

        const response = await axios.post(`${FASTAPI_URL}/chat`, {
            question,
            session_id,
            user_id,
        });

        res.json(response.data);
    } catch (err) {
        res.status(500).json({ error: err.message || "Chat request failed" });
    }
});

module.exports = router;
