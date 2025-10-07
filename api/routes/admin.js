const express = require("express");
const router = express.Router();
const { authenticate, authorize } = require("../middlewares/authMiddleware");
const { getDB } = require("../utils/db"); // Assuming you have a MongoDB helper


router.get("/feedback", authenticate, async (req, res) => {
    const db = getDB();

    try {
        const feedback = await db.collection("feedback")
            .find({})
            .sort({ timestamp: -1 })
            .toArray();

        res.json({ status: "success", feedback });
    } catch (err) {
        console.error("Feedback fetch error:", err);
        res.status(500).json({ status: "error", message: "Failed to fetch feedback" });
    }
});

router.get("/feedback/summary", authenticate, async (req, res) => {
    const db = getDB();

    try {
        const totalFeedback = await db.collection("feedback").countDocuments({});
        const likes = await db.collection("feedback").countDocuments({ rating: 1 });
        const dislikes = await db.collection("feedback").countDocuments({ rating: 0 });

        res.json({
            status: "success",
            summary: {
                total: totalFeedback,
                likes,
                dislikes,
                like_ratio: `${((likes / totalFeedback) * 100).toFixed(1)}%`
            }
        });
    } catch (err) {
        console.error("Summary error:", err);
        res.status(500).json({ status: "error", message: "Failed to fetch summary" });
    }
});

module.exports = router;
