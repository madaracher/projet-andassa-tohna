// Project andassa tohna - shared frontend helpers (session, API calls, navigation)
const API_BASE = "http://localhost:8000/api";
const PASSWORD_RULE = "At least 8 characters, with at least one uppercase letter and one number.";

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
  return password.length >= 8 && /[A-Z]/.test(password) && /\d/.test(password);
}

// ---------- Log out ----------
async function logout() {
  const session = Auth.getSession();
  if (session && session.access_token) {
    await apiRequest("POST", "/auth/logout", null, session.access_token);
  }
  Auth.clearSession(); // the browser forgets the session even if the server call failed
  window.location.href = "index.html";
}

// Reads "#access_token=...&type=recovery" style parameters sent back by Supabase.
function readHashParams() {
  const params = new URLSearchParams(window.location.hash.replace(/^#/, ""));
  const result = {};
  params.forEach((value, key) => (result[key] = value));
  return result;
}

function clearHash() {
  history.replaceState(null, "", window.location.pathname + window.location.search);
}

// ---------- Google (US1.1.2) ----------
// Adds "Continue with Google" inside the element with this id. The page must load js/i18n.js.
function renderGoogleButton(containerId) {
  const box = document.getElementById(containerId);
  box.innerHTML = `
    <a class="btn-google" href="${API_BASE}/auth/google">
      <img src="img/google.svg" alt="" width="20" height="20" />
      <span data-i18n="googleButton"></span>
    </a>
    <p class="small">
      <span data-i18n="googleTerms"></span>
      <a href="terms.html" target="_blank" rel="noopener" data-i18n="terms"></a>
      <span data-i18n="acceptAnd"></span>
      <a href="privacy.html" target="_blank" rel="noopener" data-i18n="privacy"></a>
    </p>
    <div class="divider"><span data-i18n="or"></span></div>`;
  applyTranslations();
}

// Loads the profile from the backend and saves it in the session. Returns null if it fails.
async function refreshCurrentUser() {
  const session = Auth.getSession();
  if (!session || !session.access_token) return null;
  const res = await apiRequest("GET", "/auth/me", null, session.access_token);
  if (res.status === 401) Auth.clearSession();
  if (!res.ok) return null;
  session.user = res.data.user;
  Auth.saveSession(session);
  return session.user;
}

// ---------- LTR / RTL (Hebrew) ----------
function applyDirection() {
  document.documentElement.dir = localStorage.getItem("dir") || "ltr";
}

function toggleDirection() {
  const next = document.documentElement.dir === "rtl" ? "ltr" : "rtl";
  localStorage.setItem("dir", next);
  applyDirection();
  document.dispatchEvent(new Event("directionchange"));
}

// ---------- Navigation bar ----------
// Pages that load js/i18n.js get a translated menu; the others keep the English text.
function navText(key, english) {
  return typeof t === "function" ? t(key) : english;
}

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
  const addLink = (href, text) => {
    const link = document.createElement("a");
    link.href = href;
    link.textContent = text;
    links.appendChild(link);
  };
  addLink("index.html", navText("navHome", "Home"));

  if (Auth.isLoggedIn()) {
    const user = (Auth.getSession() || {}).user || {};
    const hello = document.createElement("span");
    hello.className = "hello";
    hello.textContent = navText("navHello", "Hello,") + " " + (user.full_name || user.email || "user");
    links.appendChild(hello);

    const logoutButton = document.createElement("button");
    logoutButton.type = "button";
    logoutButton.className = "link-button";
    logoutButton.id = "logoutButton";
    logoutButton.textContent = navText("navLogout", "Log out");
    logoutButton.addEventListener("click", logout);
    links.appendChild(logoutButton);
  } else {
    addLink("login.html", navText("navLogin", "Log in"));
    addLink("register.html", navText("navRegister", "Register"));
  }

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
document.addEventListener("directionchange", renderNav);
