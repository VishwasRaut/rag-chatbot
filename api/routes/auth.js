// api/routes/auth.js
const express = require("express");
const router = express.Router();
const axios = require("axios");
const jwt = require("jsonwebtoken");
const bcrypt = require("bcryptjs");
const dotenv = require("dotenv");

const { setTokenCookie } = require("../utils/cookie");
const { generateToken } = require("../utils/jwt");
dotenv.config();
const FASTAPI_URL = process.env.FASTAPI_URL;

console.log(FASTAPI_URL);

// POST /auth/register
router.post("/signup", async (req, res) => {
    try {
        const response = await axios.post(`${FASTAPI_URL}/auth/signup`, req.body);
        res.status(200).json(response.data);
    } catch (err) {
        res.status(err.response?.status || 500).json({
            error: err.response?.data?.detail || "Registration failed"
        });
    }
});

// POST /auth/login
router.post("/login", async (req, res) => {
    try {
        const response = await axios.post(`${FASTAPI_URL}/auth/login`, req.body);

        // ✅ Optional: Set token in cookies
        res.cookie("token", response.data.access_token, {
            httpOnly: true,
            secure: false,  // change to true if using HTTPS
            sameSite: "Lax",
            maxAge: 24 * 60 * 60 * 1000, // 1 day
        });

        res.status(200).json({
            msg: "Login successful",
            access_token: response.data.access_token,
        });
    } catch (err) {
        console.error("Login error:", err.response?.data || err.message);
        res.status(500).json({ error: "Login failed" });
    }
});

module.exports = router;
