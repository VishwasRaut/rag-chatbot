// api/app.js
const express = require("express");
const cors = require("cors");
const dotenv = require("dotenv");
const cookieParser = require("cookie-parser");
const protectedRoutes = require("./routes/protected");
const authRouter = require("./routes/auth");
const feedbackRoutes = require("./routes/feedback");
const adminRoutes = require("./routes/admin");
// const adminRoutes = require("./routes/admin");
const { connectDB } = require("./utils/db");

dotenv.config();

const app = express();

app.use(cors({
    origin: process.env.CLIENT_URL,  // React app domain
    credentials: true,
}));


connectDB().catch((err) => {
    console.error("❌ DB connection failed:", err);
    process.exit(1);
});


app.use(express.json());
app.use(cookieParser());

// ✅ Register auth routes at /api/auth
app.use("/api/auth", authRouter);
app.use("/api", protectedRoutes);  // 🔐 All secured APIs go under /api
app.use("/api/feedback", feedbackRoutes); // User routes
app.use("/admin", adminRoutes);  
// app.use("/api/admin", adminRoutes);

// Health check route
app.get("/", (req, res) => {
    res.send("Node.js Middleware is running 🚀");
});

const PORT = process.env.PORT || 5000;
app.listen(PORT, () => {
    console.log(`🚀 Server running on http://localhost:${PORT}`);
});
