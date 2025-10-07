// api/utils/cookie.js
const setTokenCookie = (res, token) => {
    res.cookie("token", token, {
        httpOnly: true,
        secure: process.env.NODE_ENV === "production",
        sameSite: "Lax",
        maxAge: 1000 * 60 * 60, // 1 hour
    });
};

module.exports = { setTokenCookie };
