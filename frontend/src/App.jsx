// import React, { useEffect, useState } from "react";
// import Login from "./components/Login";
// import SignUp from "./components/SignUp";
// import Dashboard from "./components/Dashboard";
// import { jwtDecode } from "jwt-decode";

// function App() {
//   const [currentView, setCurrentView] = useState("login");
//   const [user, setUser] = useState(null);

//   // Check if token exists and is valid on mount
//   useEffect(() => {
//     const token = localStorage.getItem("token");

//     if (token) {
//       try {
//         const decoded = jwtDecode(token);
//         const now = Date.now() / 10000; // token expiry is in seconds

//         if (decoded.exp < now) {
//           console.warn("Token expired. Logging out...");
//           localStorage.removeItem("token");
//           setCurrentView("login");
//         } else {
//           setUser(decoded); // ✅ contains email, role, etc.
//           setCurrentView("dashboard");
//         }
//       } catch (err) {
//         console.error("Invalid token", err);
//         localStorage.removeItem("token");
//         setCurrentView("login");
//       }
//     }
//   }, []);

//   // After login: store token, decode it, update state
//   const handleLoginSuccess = (token) => {
//     try {
//       localStorage.setItem("token", token);
//       const decoded = jwtDecode(token);
//       console.log(decoded);

//       setUser(decoded);
//       setCurrentView("dashboard");
//     } catch (err) {
//       console.error("Login token is invalid", err);
//     }
//   };

//   const handleLogout = () => {
//     localStorage.removeItem("token");
//     setUser(null);
//     setCurrentView("login");
//   };

//   return (
//     <div className="min-h-screen bg-gray-50">
//       {currentView === "login" && (
//         <Login
//           onLoginSuccess={handleLoginSuccess}
//           onSwitchToSignup={() => setCurrentView("signup")}
//         />
//       )}

//       {currentView === "signup" && (
//         <SignUp
//           onSignupSuccess={() => setCurrentView("login")}
//           onSwitchToLogin={() => setCurrentView("login")}
//         />
//       )}
//       {currentView === "upload" && (
//         <Upload
//           onUploadSuccess={() => setCurrentView("dashboard")}
//           onLogout={handleLogout}
//         />
//       )}
//       {currentView === "dashboard" && (
//         <Dashboard user={user} onLogout={handleLogout} />
//       )}
//     </div>
//   );
// }

// export default App;

import React, { useEffect, useState } from "react";
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";
import Login from "./components/Login";
import SignUp from "./components/SignUp";
import Dashboard from "./components/Dashboard";
import Upload from "./components/Upload";
import ChatWithFiles from "./components/ChatWithFiles"; // ✅ New chat page
import { jwtDecode } from "jwt-decode";

function App() {
  const [user, setUser] = useState(null);

  // Check token on page load
  useEffect(() => {
    const token = localStorage.getItem("token");
    if (token) {
      try {
        const decoded = jwtDecode(token);
        const now = Date.now() / 1000; // expiry in seconds

        if (decoded.exp < now) {
          console.warn("Token expired. Logging out...");
          localStorage.removeItem("token");
          setUser(null);
        } else {
          setUser(decoded);
        }
      } catch (err) {
        console.error("Invalid token", err);
        localStorage.removeItem("token");
        setUser(null);
      }
    }
  }, []);

  // After login
  const handleLoginSuccess = (token) => {
    try {
      localStorage.setItem("token", token);
      const decoded = jwtDecode(token);
      setUser(decoded);
    } catch (err) {
      console.error("Invalid login token", err);
    }
  };

  // Logout
  const handleLogout = () => {
    localStorage.removeItem("token");
    setUser(null);
  };

  // Route protection wrapper
  const PrivateRoute = ({ children }) => {
    return user ? children : <Navigate to="/login" />;
  };

  return (
    <Router>
      <Routes>
        {/* Public routes */}
        <Route
          path="/login"
          element={
            !user ? (
              <Login onLoginSuccess={handleLoginSuccess} />
            ) : (
              <Navigate to="/upload" />
            )
          }
        />
        <Route
          path="/signup"
          element={!user ? <SignUp /> : <Navigate to="/upload" />}
        />

        {/* Protected routes */}
        <Route
          path="/upload"
          element={
            <PrivateRoute>
              <Upload onLogout={handleLogout} />
            </PrivateRoute>
          }
        />
        <Route
          path="/dashboard"
          element={
            <PrivateRoute>
              <Dashboard user={user} onLogout={handleLogout} />
            </PrivateRoute>
          }
        />
        <Route
          path="/chat"
          element={
            <PrivateRoute>
              <ChatWithFiles onLogout={handleLogout} />
            </PrivateRoute>
          }
        />

        {/* Default route */}
        <Route
          path="*"
          element={<Navigate to={user ? "/upload" : "/login"} />}
        />
      </Routes>
    </Router>
  );
}

export default App;
