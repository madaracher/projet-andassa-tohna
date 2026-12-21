// Project andassa tohna - shared frontend helpers (session, API calls, navigation)
const API_BASE = "http://localhost:8000/api";
const PASSWORD_RULE = "At least 8 characters, with at least one letter and one number.";

// ---------- Session (stored in the browser) ----------
const Auth = {
  getSession() {
    try {
      return JSON.parse(localStorage.getItem("session"));
    } catch (e) {
      return null;
    }
  },
  saveSession(session) {
    localStorage.setItem("session", JSON.stringify(session));
  },
  clearSession() {
    localStorage.removeItem("session");
  },
  isLoggedIn() {
    const s = Auth.getSession();
    return !!(s && s.access_token && (!s.expires_at || s.expires_at > Date.now() / 1000));
  },
};

// ---------- API ----------
async function apiRequest(method, path, body, token) {
  const headers = { "Content-Type": "application/json" };
  if (token) headers["Authorization"] = "Bearer " + token;
  try {
    const res = await fetch(API_BASE + path, {
      method,
      headers,
      body: body ? JSON.stringify(body) : undefined,
    });
    let data = {};
    try {
      data = await res.json();
    } catch (e) {
      data = {};
    }
    return { ok: res.ok, status: res.status, data };
  } catch (e) {
    return { ok: false, status: 0, data: { detail: "Cannot reach the server. Is the backend running?" } };
  }
}

// Turns a FastAPI error (string or list of validation errors) into readable text.
function errorText(data) {
  if (!data || !data.detail) return "Something went wrong. Please try again.";
  if (typeof data.detail === "string") return data.detail;
  if (Array.isArray(data.detail)) {
    return data.detail.map((e) => String(e.msg || "").replace(/^Value error, /, "")).join(" ");
  }
  return "Something went wrong. Please try again.";
}

// ---------- UI helpers ----------
function showMessage(element, text, type) {
  element.className = "message " + (type || "error");
  if (Array.isArray(text)) {
    element.innerHTML = "";
    const ul = document.createElement("ul");
    text.forEach((t) => {
      const li = document.createElement("li");
      li.textContent = t;
      ul.appendChild(li);
    });
    element.appendChild(ul);
  } else {
    element.textContent = text;
  }
}

function clearMessage(element) {
  element.className = "message";
  element.textContent = "";
}

function isValidEmail(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
}

function isValidPassword(password) {
  return password.length >= 8 && /[A-Za-z]/.test(password) && /\d/.test(password);
}

// ---------- LTR / RTL (Hebrew) ----------
function applyDirection() {
  document.documentElement.dir = localStorage.getItem("dir") || "ltr";
}

function toggleDirection() {
  const next = document.documentElement.dir === "rtl" ? "ltr" : "rtl";
  localStorage.setItem("dir", next);
  applyDirection();
}

// ---------- Navigation bar ----------
function renderNav() {
  const nav = document.getElementById("nav");
  if (!nav) return;
  nav.className = "nav";
  nav.innerHTML = "";

  const brand = document.createElement("a");
  brand.href = "index.html";
  brand.className = "brand";
  brand.textContent = "Andassa Tohna";
  nav.appendChild(brand);

  const links = document.createElement("div");
  links.className = "links";
  links.innerHTML = '<a href="index.html">Home</a><a href="register.html">Register</a>';

  const dirButton = document.createElement("button");
  dirButton.className = "dir-toggle";
  dirButton.type = "button";
  dirButton.textContent = "LTR / RTL";
  dirButton.addEventListener("click", toggleDirection);
  links.appendChild(dirButton);

  nav.appendChild(links);
}

applyDirection();
document.addEventListener("DOMContentLoaded", renderNav);
