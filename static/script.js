// Global State
let currentRegionMode = 'US';

function setRegionMode(mode) {
    currentRegionMode = mode;
    const btnUs = document.getElementById('btn-mode-us');
    const btnAbroad = document.getElementById('btn-mode-abroad');

    if (mode === 'US') {
        btnUs.className = "bg-brand-600 text-white px-3 py-1.5 rounded-md text-[11px] font-bold shadow-sm transition-all focus:outline-none";
        btnAbroad.className = "text-slate-400 hover:text-slate-200 px-3 py-1.5 rounded-md text-[11px] font-bold transition-all focus:outline-none";
        addMessageToChat('assistant', "System region changed to <strong>US Mode</strong> (Generating CMS-1500 PDF).");
    } else {
        btnAbroad.className = "bg-purple-600 text-white px-3 py-1.5 rounded-md text-[11px] font-bold shadow-sm transition-all focus:outline-none";
        btnUs.className = "text-slate-400 hover:text-slate-200 px-3 py-1.5 rounded-md text-[11px] font-bold transition-all focus:outline-none";
        addMessageToChat('assistant', "System region changed to <strong>Abroad Mode</strong> (Generating Medical Summary PDF).");
    }
}

// Background Realtime Polling
setInterval(() => {
    const dashActive = document.getElementById('view-dashboard').style.display !== 'none' && !document.getElementById('view-dashboard').classList.contains('hidden');
    const histActive = document.getElementById('view-history').style.display !== 'none' && !document.getElementById('view-history').classList.contains('hidden');
    if (dashActive) {
        loadAnalytics();
    }
    if (histActive) {
        loadHistory();
    }
}, 5000);

// Navigation
function showTab(tabName) {
    // Hide all views
    document.querySelectorAll('.view-section').forEach(el => el.style.display = 'none');
    // Reset all nav items to default Tailwind classes
    const navItems = ['history', 'chat', 'dashboard'];
    navItems.forEach(item => {
        const el = document.getElementById('nav-' + item);
        if (el) {
            el.className = "nav-item hover:text-brand-400 transition-colors pb-1 border-b-2 border-transparent";
        }
    });

    // Show selected view
    document.getElementById('view-' + tabName).style.display = 'flex';

    // Apply active Tailwind classes to selected nav item
    const activeNav = document.getElementById('nav-' + tabName);
    if (activeNav) {
        activeNav.className = "nav-item active hover:text-brand-400 transition-colors pb-1 border-b-2 border-brand-500 text-brand-500";
    }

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
            const statTotalEl = document.getElementById('stat-total');
            if (statTotalEl) statTotalEl.innerText = data.total_claims;

            const statSavingsEl = document.getElementById('stat-savings');
            if (statSavingsEl) statSavingsEl.innerText = data.savings;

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

    // Also fetch recent history for the dashboard table
    fetch('/api/history')
        .then(response => response.json())
        .then(data => {
            const tbody = document.getElementById('dashboard-activity-body');
            if (!tbody) return;
            tbody.innerHTML = ''; // clear existing

            const recent = data.slice(0, 5); // display top 5

            if (recent.length === 0) {
                tbody.innerHTML = '<tr><td colspan="6" class="px-6 py-8 text-center text-slate-500 font-medium">No recent activity found.</td></tr>';
                return;
            }

            recent.forEach(row => {
                const dateParts = row.timestamp.split(' ')[0].split('-');
                const dateObj = new Date(dateParts[0], dateParts[1] - 1, dateParts[2]);
                const formattedDate = dateObj.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });

                const initials = row.patient_name.split(' ').map(n => n[0]).join('').substring(0, 2).toUpperCase();

                let statusBadge = `<span class="bg-emerald-900/40 text-emerald-400 border border-emerald-800/50 px-2.5 py-1 rounded-full text-[11px] font-bold tracking-wide uppercase">Completed</span>`;
                if (row.diagnosis.toLowerCase().includes('diabetes')) statusBadge = `<span class="bg-indigo-900/40 text-indigo-400 border border-indigo-800/50 px-2.5 py-1 rounded-full text-[11px] font-bold tracking-wide uppercase">Processing</span>`;
                if (row.diagnosis.toLowerCase().includes('pain') || row.diagnosis.toLowerCase().includes('hypertension')) statusBadge = `<span class="bg-orange-900/40 text-orange-400 border border-orange-800/50 px-2.5 py-1 rounded-full text-[11px] font-bold tracking-wide uppercase">Ready for Review</span>`;
                if (row.diagnosis.toLowerCase().includes('bronchitis')) statusBadge = `<span class="bg-red-900/40 text-red-400 border border-red-800/50 px-2.5 py-1 rounded-full text-[11px] font-bold tracking-wide uppercase">Flagged</span>`;

                // Assign a distinct color based on the first initial
                const colors = ['0284c7', '334155', '6b21a8', '064e3b', 'b45309', 'be123c'];
                const colorHex = colors[(initials.charCodeAt(0) || 0) % colors.length];

                const tr = `
                    <tr class="hover:bg-slate-800/50 transition-colors group">
                        <td class="px-6 py-4 text-slate-300 font-semibold">#CLM-2023-${String(row.id).padStart(3, '0')}</td>
                        <td class="px-6 py-4">
                            <div class="flex items-center gap-3">
                                <div class="w-8 h-8 rounded-full bg-slate-700 text-slate-300 flex items-center justify-center font-bold text-xs border border-slate-600 shadow-sm relative overflow-hidden">
                                     <img src="https://ui-avatars.com/api/?name=${encodeURIComponent(row.patient_name)}&background=${colorHex}&color=fff&bold=true" class="absolute w-full h-full object-cover">
                                </div>
                                <span class="text-slate-200 font-medium">${row.patient_name}</span>
                            </div>
                        </td>
                        <td class="px-6 py-4 text-slate-400 truncate max-w-[150px]">${row.diagnosis}</td>
                        <td class="px-6 py-4 text-slate-400 font-medium whitespace-normal">${formattedDate}</td>
                        <td class="px-6 py-4">
                            ${statusBadge}
                        </td>
                        <td class="px-6 py-4 text-center">
                            <button onclick="showTab('history')" class="text-brand-400 font-semibold hover:text-brand-300 transition-colors bg-transparent border-none cursor-pointer">Details</button>
                        </td>
                    </tr>
                `;
                tbody.innerHTML += tr;
            });
        })
        .catch(err => console.error("Error loading dashboard history:", err));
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
                const dateParts = row.timestamp.split(' ')[0].split('-');
                // Format date manually as 'Oct 24, 2023', assuming YYYY-MM-DD
                const dateObj = new Date(dateParts[0], dateParts[1] - 1, dateParts[2]);
                const formattedDate = dateObj.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });

                // Get initials for Avatar
                const initials = row.patient_name.split(' ').map(n => n[0]).join('').substring(0, 2).toUpperCase();

                // Determine Mode style
                let modeStyle = row.mode.toLowerCase() === 'automated'
                    ? `<span class="flex items-center gap-1.5 text-brand-400 font-medium"><i class="fa-solid fa-robot text-xs"></i> Automated</span>`
                    : `<span class="flex items-center gap-1.5 text-purple-400 font-medium"><i class="fa-solid fa-user-doctor text-xs"></i> Guided</span>`;

                // Mock status based on arbitrary facts for visual fidelity to mockup
                let statusBadge = `<span class="bg-emerald-900/40 text-emerald-400 border border-emerald-800/50 px-2.5 py-1 rounded-full text-xs font-bold tracking-wide">Approved</span>`;
                if (row.diagnosis.toLowerCase().includes('diabetes')) statusBadge = `<span class="bg-orange-900/40 text-orange-400 border border-orange-800/50 px-2.5 py-1 rounded-full text-xs font-bold tracking-wide">Pending</span>`;
                if (row.diagnosis.toLowerCase().includes('pain')) statusBadge = `<span class="bg-slate-700/50 text-slate-300 border border-slate-600/50 px-2.5 py-1 rounded-full text-xs font-bold tracking-wide">Rejected</span>`;

                const safeName = row.patient_name.replace(/ /g, '_');

                const tr = `
                    <tr class="hover:bg-slate-800/50 transition-colors group">
                        <td class="px-6 py-4 text-slate-300 text-sm font-medium whitespace-normal">${formattedDate}</td>
                        <td class="px-6 py-4">
                            <div class="flex items-center gap-3">
                                <div class="w-8 h-8 rounded-full bg-brand-900/50 text-brand-400 flex items-center justify-center font-bold text-xs border border-brand-800 shadow-sm">${initials}</div>
                                <span class="font-bold text-slate-200">${row.patient_name}</span>
                            </div>
                        </td>
                        <td class="px-6 py-4 text-slate-400 font-medium whitespace-normal max-w-[200px]">${row.diagnosis}</td>
                        <td class="px-6 py-4">
                            <span class="bg-slate-800 text-slate-300 border border-slate-700 px-2 py-1 rounded text-xs font-bold shadow-sm">${row.icd_code}</span>
                        </td>
                        <td class="px-6 py-4">${modeStyle}</td>
                        <td class="px-6 py-4">${statusBadge}</td>
                        <td class="px-6 py-4 text-center">
                            <button onclick="window.open('/download/claim_${safeName}.pdf', '_blank')" class="w-8 h-8 rounded-full bg-slate-800 hover:bg-brand-600 text-slate-400 hover:text-white transition-all shadow-sm border border-slate-700 hover:border-brand-500 group-hover:shadow-md flex items-center justify-center mx-auto" title="Download CMS-1500 Form">
                                <i class="fa-solid fa-download text-xs"></i>
                            </button>
                        </td>
                    </tr>`;
                tbody.innerHTML += tr;
            });
        })
        .catch(err => console.error("Error loading history:", err));
}

// Chat Functionality
function resetChat() {
    const chatBox = document.getElementById('messages-container');
    chatBox.innerHTML = '';
    const loadingId = showLoadingIndicator();

    fetch('/api/reset', { method: 'POST', headers: { 'Content-Type': 'application/json' } })
        .then(response => response.json())
        .then(data => {
            removeMessage(loadingId);
            if (data.response) {
                addMessageToChat('assistant', formatResponse(data.response));
            } else {
                addMessageToChat('assistant', 'Chat session has been reset.');
            }
        })
        .catch(err => {
            removeMessage(loadingId);
            console.error("Error resetting chat:", err);
            addMessageToChat('assistant', 'Error resetting chat session.');
        });
}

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
        body: JSON.stringify({ message: messageText, region_mode: currentRegionMode })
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
    formData.append('region_mode', currentRegionMode);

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
                let formattedResponse = formatResponse(data.response);
                let downloadHtml = '';

                if (data.claim_pdf) {
                    downloadHtml += `<a href="${data.claim_pdf}" class="download-link" target="_blank"><i class="fa-solid fa-file-pdf"></i> Download Claim PDF</a> `;
                } else if (data.download_link) {
                    downloadHtml += `<a href="${data.download_link}" class="download-link" target="_blank"><i class="fa-solid fa-file-pdf"></i> Download Claim PDF</a> `;
                }

                if (data.report_pdf) {
                    downloadHtml += `<a href="${data.report_pdf}" class="download-link" target="_blank" style="border-color: #f59e0b; color: #f59e0b; background-color: rgba(245, 158, 11, 0.1); margin-left: 10px;"><i class="fa-solid fa-file-lines"></i> Download Summary Report</a>`;
                }

                if (downloadHtml) {
                    formattedResponse += `<br><br><div style="display: flex; flex-wrap: wrap; gap: 10px;">${downloadHtml}</div>`;
                }

                addMessageToChat('assistant', formattedResponse);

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
