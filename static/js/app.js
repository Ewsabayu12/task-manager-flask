console.log("APP JS LOADED")

// ======================
// LOAD TASKS
// ======================
function loadTasks() {
    fetch("/api/my-tasks")
        .then(res => res.json())
        .then(tasks => {

            let html = ""

            tasks.forEach(task => {
                html += `
                    <div class="task-card ${task.is_done ? 'done' : ''}">
                        <p>${task.isi}</p>
                
                        <button onclick="toggleTask(${task.id})">
                            ${task.is_done ? "Undo" : "selesai"}
                        </button>

                  
                        <button onclick="deleteTask(${task.id})">Delete</button>
                        <button onclick="editTask(${task.id}, '${task.isi}')">Edit</button>
                    </div>
                `
            })
            document.getElementById("task-list").innerHTML = html
        })
}


// ======================
// DELETE TASK
// ======================
function deleteTask(id) {
    fetch(`/api/tasks/${id}`, {
        method: "DELETE"
    })
    .then(res => res.json())
    .then(() => loadTasks())
}

// ======================
// EDIT TASK
// ======================
function editTask(id, oldText) {
    let newText = prompt("Edit task:", oldText)

    if (!newText) return

    fetch(`/api/tasks/${id}`, {
        method: "PUT",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            isi: newText
        })
    })
    .then(res => res.json())
    .then(() => loadTasks())
}
// ======================
// TOGGLE DONE
// ======================
function toggleTask(id){
    fetch(`/api/tasks/${id}/toggle`, {
        method: "PUT"
    })
    .then(res => res.json())
    .then(() => loadTasks())
}

// ======================
// INIT (PENTING)
// ======================
document.addEventListener("DOMContentLoaded", function () {

    document.getElementById("task-form")
        .addEventListener("submit", function (e) {
            e.preventDefault()

            let isiTask = document.getElementById("task-input").value

            fetch("/api/tasks", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    isi: isiTask
                })
            })
            .then(res => res.json())
            .then(() => {
                document.getElementById("task-input").value = ""
                loadTasks()
            })
        })

    loadTasks()
})