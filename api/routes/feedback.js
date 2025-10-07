const express = require("express");
const router = express.Router();

router.post("/feedback", async (req, res) => {
    const db = getDB();
    const {
        user_id,
        session_id,
        question,
        answer,
        rating, // 1 or 0
        comment
    } = req.body;

    if (!user_id || !question || !answer || typeof rating !== "number") {
        return res.status(400).json({ message: "Missing required fields" });
    }

    try {
        await db.collection("feedback").insertOne({
            user_id,
            session_id,
            question,
            answer,
            rating,
            comment,
            timestamp: new Date()
        });

        res.json({ status: "success", message: "Feedback recorded" });
    } catch (err) {
        console.error("Feedback save error:", err);
        res.status(500).json({ status: "error", message: "Failed to save feedback" });
    }
});

module.exports = router;