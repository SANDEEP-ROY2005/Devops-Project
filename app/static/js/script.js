"use strict";

const addForm = document.getElementById("add-task-form");
const titleInput = document.getElementById("task-title");
const descriptionInput = document.getElementById("task-description");
const priorityInput = document.getElementById("task-priority");

const pendingList = document.getElementById("pending-list");
const completedList = document.getElementById("completed-list");
const pendingEmpty = document.getElementById("pending-empty");
const completedEmpty = document.getElementById("completed-empty");

const totalCountEl = document.getElementById("total-count");
const pendingCountEl = document.getElementById("pending-count");
const completedCountEl = document.getElementById("completed-count");
const pendingBadgeEl = document.getElementById("pending-badge");
const completedBadgeEl = document.getElementById("completed-badge");

const alertBanner = document.getElementById("alert-banner");

const editModal = document.getElementById("edit-modal");
const editForm = document.getElementById("edit-task-form");
const editIdInput = document.getElementById("edit-task-id");
const editTitleInput = document.getElementById("edit-task-title");
const editDescriptionInput = document.getElementById("edit-task-description");
const editPriorityInput = document.getElementById("edit-task-priority");
const closeModalBtn = document.getElementById("close-modal-btn");
const cancelEditBtn = document.getElementById("cancel-edit-btn");
const modalBackdrop = document.getElementById("modal-backdrop");

let alertTimeout = null;

function showAlert(message, type = "success") {
    alertBanner.textContent = message;
    alertBanner.className = `alert alert-${type}`;
    if (alertTimeout) {
        clearTimeout(alertTimeout);
    }
    alertTimeout = setTimeout(() => {
        alertBanner.className = "alert hidden";
    }, 3500);
}

function escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
}

function createTaskElement(task) {
    const li = document.createElement("li");
    li.className = `task-item${task.completed ? " completed" : ""}`;
    li.dataset.taskId = String(task.id);

    const safeTitle = escapeHtml(task.title);
    const safeDesc = escapeHtml(task.description || "");
    const safePriority = escapeHtml(task.priority || "medium");

    const toggleLabel = task.completed ? "Mark Pending" : "Complete";
    const toggleClass = task.completed ? "btn-pending" : "btn-complete";

    li.innerHTML = `
        <div class="task-top">
            <span class="task-title">${safeTitle}</span>
            <span class="priority-tag priority-${safePriority}">${safePriority}</span>
        </div>
        ${safeDesc ? `<p class="task-description">${safeDesc}</p>` : ""}
        <div class="task-actions">
            <button type="button" class="btn btn-sm ${toggleClass} js-toggle-btn">${toggleLabel}</button>
            <button type="button" class="btn btn-sm btn-edit js-edit-btn">Edit</button>
            <button type="button" class="btn btn-sm btn-delete js-delete-btn">Delete</button>
        </div>
    `;

    li.querySelector(".js-toggle-btn").addEventListener("click", () => {
        toggleTaskStatus(task.id, !task.completed);
    });

    li.querySelector(".js-edit-btn").addEventListener("click", () => {
        openEditModal(task);
    });

    li.querySelector(".js-delete-btn").addEventListener("click", () => {
        deleteTask(task.id);
    });

    return li;
}

function renderTasks(data) {
    const tasks = data.tasks || [];
    const pendingTasks = tasks.filter((t) => !t.completed);
    const completedTasks = tasks.filter((t) => t.completed);

    pendingList.innerHTML = "";
    completedList.innerHTML = "";

    pendingTasks.forEach((task) => {
        pendingList.appendChild(createTaskElement(task));
    });

    completedTasks.forEach((task) => {
        completedList.appendChild(createTaskElement(task));
    });

    pendingEmpty.classList.toggle("hidden", pendingTasks.length > 0);
    completedEmpty.classList.toggle("hidden", completedTasks.length > 0);

    totalCountEl.textContent = String(data.total ?? tasks.length);
    pendingCountEl.textContent = String(data.pending ?? pendingTasks.length);
    completedCountEl.textContent = String(data.completed ?? completedTasks.length);
    pendingBadgeEl.textContent = String(pendingTasks.length);
    completedBadgeEl.textContent = String(completedTasks.length);
}

async function fetchTasks() {
    try {
        const response = await fetch("/api/tasks");
        if (!response.ok) {
            throw new Error("Failed to load tasks.");
        }
        const data = await response.json();
        renderTasks(data);
    } catch (error) {
        showAlert(error.message || "Error loading tasks.", "error");
    }
}

async function addTask(event) {
    event.preventDefault();
    const title = titleInput.value.trim();
    const description = descriptionInput.value.trim();
    const priority = priorityInput.value;

    if (!title) {
        showAlert("Please enter a task title.", "error");
        return;
    }

    try {
        const response = await fetch("/api/tasks", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title, description, priority }),
        });
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || "Unable to create task.");
        }
        addForm.reset();
        priorityInput.value = "medium";
        showAlert("Task added successfully.", "success");
        await fetchTasks();
    } catch (error) {
        showAlert(error.message, "error");
    }
}

async function toggleTaskStatus(taskId, completed) {
    try {
        const response = await fetch(`/api/tasks/${taskId}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ completed }),
        });
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || "Unable to update task status.");
        }
        showAlert(
            completed ? "Task marked as completed." : "Task moved back to pending.",
            "success"
        );
        await fetchTasks();
    } catch (error) {
        showAlert(error.message, "error");
    }
}

function openEditModal(task) {
    editIdInput.value = String(task.id);
    editTitleInput.value = task.title;
    editDescriptionInput.value = task.description || "";
    editPriorityInput.value = task.priority || "medium";
    editModal.classList.remove("hidden");
    editTitleInput.focus();
}

function closeEditModal() {
    editModal.classList.add("hidden");
    editForm.reset();
}

async function saveEditedTask(event) {
    event.preventDefault();
    const taskId = editIdInput.value;
    const title = editTitleInput.value.trim();
    const description = editDescriptionInput.value.trim();
    const priority = editPriorityInput.value;

    if (!title) {
        showAlert("Task title cannot be empty.", "error");
        return;
    }

    try {
        const response = await fetch(`/api/tasks/${taskId}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ title, description, priority }),
        });
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || "Unable to update task.");
        }
        closeEditModal();
        showAlert("Task updated successfully.", "success");
        await fetchTasks();
    } catch (error) {
        showAlert(error.message, "error");
    }
}

async function deleteTask(taskId) {
    try {
        const response = await fetch(`/api/tasks/${taskId}`, {
            method: "DELETE",
        });
        const data = await response.json();
        if (!response.ok) {
            throw new Error(data.error || "Unable to delete task.");
        }
        showAlert("Task deleted successfully.", "success");
        await fetchTasks();
    } catch (error) {
        showAlert(error.message, "error");
    }
}

addForm.addEventListener("submit", addTask);
editForm.addEventListener("submit", saveEditedTask);
closeModalBtn.addEventListener("click", closeEditModal);
cancelEditBtn.addEventListener("click", closeEditModal);
modalBackdrop.addEventListener("click", closeEditModal);

document.addEventListener("DOMContentLoaded", fetchTasks);
