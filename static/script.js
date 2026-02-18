// Navigation
function showTab(tabName) {
    // Hide all views
    document.querySelectorAll('.view-section').forEach(el => el.style.display = 'none');
    document.querySelectorAll('.nav-item').forEach(el => el.classList.remove('active'));

    // Show selected view
    document.getElementById('view-' + tabName).style.display = 'flex';
    document.getElementById('nav-' + tabName).classList.add('active');

    // Load data if needed
    if (tabName === 'dashboard') loadAnalytics();
    if (tabName === 'history') loadHistory();
}

// Analytics and Dashboard
let chartInstance = null;

function loadAnalytics() {
    fetch('/api/analytics')
        .then(response => response.json())
        .then(data => {
            document.getElementById('stat-total').innerText = data.total_claims;
            document.getElementById('stat-savings').innerText = data.savings;

            // Render Chart.js
            const labels = data.top_diagnoses.map(d => d.diagnosis);
            const counts = data.top_diagnoses.map(d => d.count);

            const ctx = document.getElementById('diagnosesChart').getContext('2d');

            if (chartInstance) {
                chartInstance.destroy();
            }

            chartInstance = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: labels,
                    datasets: [{
                        label: 'Frequency of Diagnoses',
                        data: counts,
                        backgroundColor: 'rgba(6, 182, 212, 0.6)', // Primary cyan
                        borderColor: 'rgba(6, 182, 212, 1)',
                        borderWidth: 1,
                        borderRadius: 4
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: {
                        legend: {
                            labels: { color: '#94a3b8' } // Text secondary
                        }
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            grid: { color: 'rgba(255, 255, 255, 0.05)' },
                            ticks: { color: '#94a3b8' }
                        },
                        x: {
                            grid: { display: false },
                            ticks: { color: '#94a3b8' }
                        }
                    }
                }
            });
        })
        .catch(err => console.error("Error loading analytics:", err));
}

// History
function loadHistory() {
    fetch('/api/history')
        .then(response => response.json())
        .then(data => {
            const tbody = document.getElementById('history-table-body');
            tbody.innerHTML = ''; // clear existing

            if (data.length === 0) {
                tbody.innerHTML = '<tr><td colspan="6" style="text-align: center; padding: 2rem; color: var(--text-secondary);">No history available yet.</td></tr>';
                return;
            }

            data.forEach(row => {
                const date = row.timestamp.split(' ')[0];
                const tr = `
                    <tr>
                        <td>#${row.id}</td>
                        <td>${date}</td>
                        <td>${row.patient_name}</td>
                        <td>${row.diagnosis}</td>
                        <td><span class="badge badge-primary">${row.icd_code}</span></td>
                        <td>${row.mode}</td>
                    </tr>`;
                tbody.innerHTML += tr;
            });
        })
        .catch(err => console.error("Error loading history:", err));
}

// Chat Functionality
function sendMessage(text = null) {
    const inputField = document.getElementById('user-input');
    const messageText = text || inputField.value.trim();

    if (!messageText) return;

    // Display user message
    addMessageToChat('user', messageText);
    inputField.value = '';

    // Show loading indicator
    const loadingId = showLoadingIndicator();

    // Send to backend
    fetch('/api/chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ message: messageText })
    })
        .then(response => response.json())
        .then(data => {
            // Remove loading indicator
            removeMessage(loadingId);

            if (data.error) {
                addMessageToChat('assistant', 'Sorry, something went wrong: ' + data.error);
            } else {
                // Process response to formatting (replace newlines with <br>)
                let formattedResponse = formatResponse(data.response);

                // Add download links if available
                let downloadHtml = '';

                if (data.claim_pdf) {
                    downloadHtml += `<a href="${data.claim_pdf}" class="download-link" target="_blank"><i class="fa-solid fa-file-pdf"></i> Download Claim PDF</a> `;
                }
                // Backward compatibility
                else if (data.download_link) {
                    downloadHtml += `<a href="${data.download_link}" class="download-link" target="_blank"><i class="fa-solid fa-file-pdf"></i> Download Claim PDF</a> `;
                }

                if (data.report_pdf) {
                    downloadHtml += `<a href="${data.report_pdf}" class="download-link" target="_blank" style="border-color: #f59e0b; color: #f59e0b; background-color: rgba(245, 158, 11, 0.1); margin-left: 10px;"><i class="fa-solid fa-file-lines"></i> Download Summary Report</a>`;
                }

                if (downloadHtml) {
                    formattedResponse += `<br><br><div style="display: flex; flex-wrap: wrap; gap: 10px;">${downloadHtml}</div>`;
                }

                addMessageToChat('assistant', formattedResponse);

                // Check if claim details are present and save to DB
                if (data.claim_details) {
                    triggerDatabaseSave(
                        data.claim_details.patient_name,
                        data.claim_details.diagnosis,
                        data.claim_details.icd_code,
                        data.claim_details.mode
                    );
                }
            }
        })
        .catch(error => {
            removeMessage(loadingId);
            addMessageToChat('assistant', 'Error communicating with server.');
            console.error('Error:', error);
        });
}

function triggerDatabaseSave(patientName, diagnosis, icdCode, mode) {
    console.log("Saving claim to database:", patientName, diagnosis);
    fetch('/api/save_claim', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            patient_name: patientName,
            diagnosis: diagnosis,
            icd_code: icdCode,
            mode: mode
        })
    })
        .then(res => res.json())
        .then(data => console.log(data.message))
        .catch(err => console.error("Error saving claim:", err));
}

function handleKeyDown(event) {
    if (event.key === 'Enter' && !event.shiftKey) {
        event.preventDefault();
        sendMessage();
    }
}

function handleFileUpload(input) {
    const file = input.files[0];
    if (!file) return;

    // Display upload message
    addMessageToChat('user', `Uploading document: ${file.name}...`);

    const formData = new FormData();
    formData.append('file', file);

    const loadingId = showLoadingIndicator();

    fetch('/api/upload', {
        method: 'POST',
        body: formData
    })
        .then(response => response.json())
        .then(data => {
            removeMessage(loadingId);
            if (data.error) {
                addMessageToChat('assistant', 'Upload failed: ' + data.error);
            } else {
                addMessageToChat('assistant', formatResponse(data.response));
            }
        })
        .catch(error => {
            removeMessage(loadingId);
            addMessageToChat('assistant', 'Error uploading file.');
            console.error('Error:', error);
        });

    // Reset input
    input.value = '';
}

function addMessageToChat(role, content) {
    const container = document.getElementById('messages-container');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}-message`;

    const icon = role === 'user' ? '<i class="fa-solid fa-user"></i>' : '<i class="fa-solid fa-robot"></i>';

    messageDiv.innerHTML = `
        <div class="avatar">${icon}</div>
        <div class="message-content">
            <p>${content}</p>
        </div>
    `;

    container.appendChild(messageDiv);
    container.scrollTop = container.scrollHeight;

    return messageDiv.id = 'msg-' + Date.now();
}

function showLoadingIndicator() {
    const container = document.getElementById('messages-container');
    const messageDiv = document.createElement('div');
    messageDiv.className = 'message assistant-message';
    messageDiv.id = 'loading-' + Date.now();

    messageDiv.innerHTML = `
        <div class="avatar"><i class="fa-solid fa-robot"></i></div>
        <div class="message-content">
            <div class="typing-indicator">
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
                <div class="typing-dot"></div>
            </div>
        </div>
    `;

    container.appendChild(messageDiv);
    container.scrollTop = container.scrollHeight;
    return messageDiv.id;
}

function removeMessage(id) {
    const element = document.getElementById(id);
    if (element) {
        element.remove();
    }
}

function formatResponse(text) {
    // Basic formatting: newlines to <br>
    // Bold text **text** to <strong>text</strong>
    let formatted = text.replace(/\n/g, '<br>');
    formatted = formatted.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    return formatted;
}
