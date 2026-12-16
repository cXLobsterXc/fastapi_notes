const API_URL = "http://127.0.0.1:8000";
let currentTab = "login";
let token = localStorage.getItem("token");

function switchTab(tab) {
    currentTab = tab;
    document.getElementById("tab-login").classList.toggle("active", tab === "login");
    document.getElementById("tab-register").classList.toggle("active", tab === "register");
    document.getElementById("auth-btn").textContent = tab === "login" ? "Войти" : "Зарегистрироваться";
}

async function handleAuth(event) {
    event.preventDefault();
    const email = document.getElementById("email").value;
    const password = document.getElementById("password").value;
    const errorEl = document.getElementById("auth-error");
    errorEl.textContent = "";

    try {
        let response;
        if (currentTab === "login") {
            const formData = new FormData();
            formData.append("username", email);
            formData.append("password", password);
            response = await fetch(`${API_URL}/login`, {
                method: "POST",
                body: formData
            });
        } else {
            response = await fetch(`${API_URL}/register`, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ email, password })
            });
        }

        if (!response.ok) {
            const err = await response.json();
            throw new Error(err.detail || "Ошибка авторизации");
        }

        const data = await response.json();
        token = data.access_token;
        localStorage.setItem("token", token);
        showNotesSection();
        loadNotes();
    } catch (e) {
        errorEl.textContent = e.message;
    }
}

function showNotesSection() {
    document.getElementById("auth-section").classList.add("hidden");
    document.getElementById("notes-section").classList.remove("hidden");
}

function logout() {
    localStorage.removeItem("token");
    token = null;
    document.getElementById("auth-section").classList.remove("hidden");
    document.getElementById("notes-section").classList.add("hidden");
}

async function loadNotes() {
    if (!token) return;
    try {
        const response = await fetch(`${API_URL}/notes`, {
            headers: { "Authorization": `Bearer ${token}` }
        });
        if (!response.ok) throw new Error("Ошибка загрузки заметок");
        const notes = await response.json();
        renderNotes(notes);
    } catch (e) {
        console.error(e);
    }
}

function renderNotes(notes) {
    const container = document.getElementById("notes-list");
    container.innerHTML = "";
    notes.forEach(note => {
        const div = document.createElement("div");
        div.className = "note";
        div.innerHTML = `
            <h3>${note.title}</h3>
            <p>${note.content}</p>
            <button class="delete-btn" onclick="deleteNote(${note.id})">🗑️</button>
        `;
        container.appendChild(div);
    });
}

async function createNote(event) {
    event.preventDefault();
    const title = document.getElementById("note-title").value;
    const content = document.getElementById("note-content").value;
    if (!token) return;

    try {
        const response = await fetch(`${API_URL}/notes`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}`
            },
            body: JSON.stringify({ title, content })
        });
        if (!response.ok) throw new Error("Ошибка создания заметки");
        document.getElementById("note-title").value = "";
        document.getElementById("note-content").value = "";
        loadNotes();
    } catch (e) {
        alert(e.message);
    }
}

async function deleteNote(id) {
    if (!token) return;
    if (!confirm("Удалить заметку?")) return;
    try {
        const response = await fetch(`${API_URL}/notes/${id}`, {
            method: "DELETE",
            headers: { "Authorization": `Bearer ${token}` }
        });
        if (!response.ok) throw new Error("Ошибка удаления");
        loadNotes();
    } catch (e) {
        alert(e.message);
    }
}

if (token) {
    showNotesSection();
    loadNotes();
}