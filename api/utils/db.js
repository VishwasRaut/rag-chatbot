// api/utils/db.js
const { MongoClient } = require("mongodb");
const dotenv = require("dotenv");

dotenv.config();

let db;

const connectDB = async () => {
    if (db) return db; // Already connected

    const client = new MongoClient(process.env.MONGO_URI, {
        useNewUrlParser: true,
        useUnifiedTopology: true,
    });

    await client.connect();
    db = client.db(process.env.MONGO_DB_NAME || "rag-chatbot");
    console.log("✅ MongoDB connected");
    return db;
};

const getDB = () => {
    if (!db) {
        throw new Error("❌ DB not initialized. Call connectDB() first.");
    }
    return db;
};

module.exports = {
    connectDB,
    getDB
};
