// Auto-detect API base URL (works for both localhost and deployed server)
const API_BASE = window.location.origin + '/api';

// Auto-detect noVNC URL (Android live viewer)
const NOVNC_URL = window.location.protocol + '//' + window.location.hostname + ':6080';

// State
let currentFilter = 'all';
let flows = [];
let runs = [];
let runsOverTimeChart = null;
let usageChart = null;
let autoRefreshInterval = null;
let currentPage = 'flows';

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initNavigation();
    initCharts();
    loadData();
    initFilters();
    initForms();

    // Auto-refresh only when needed (not on Mobile Testing page)
    startAutoRefresh();
});

// Navigation
function initNavigation() {
    const navItems = document.querySelectorAll('.nav-item');

    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();

            // Update active state
            navItems.forEach(nav => nav.classList.remove('active'));
            item.classList.add('active');

            // Show corresponding page
            const page = item.dataset.page;
            currentPage = page;
            showPage(page);

            // Manage auto-refresh based on page
            if (page === 'mobile-testing') {
                stopAutoRefresh(); // Stop polling on mobile testing page
            } else {
                startAutoRefresh(); // Resume polling on other pages
            }
        });
    });
}

function showPage(pageName) {
    const pages = document.querySelectorAll('.page');
    pages.forEach(page => page.style.display = 'none');

    const targetPage = document.getElementById(`${pageName}-page`);
    if (targetPage) {
        targetPage.style.display = 'block';
    }
}

// Auto-refresh management (stop continuous polling on mobile testing page)
function startAutoRefresh() {
    stopAutoRefresh(); // Clear any existing interval
    if (currentPage !== 'mobile-testing') {
        // Only refresh on Dashboard, Flows, and Runs pages
        // Increased to 10 seconds to reduce server load
        autoRefreshInterval = setInterval(() => {
            if (currentPage !== 'mobile-testing') {
                loadData();
            }
        }, 10000);
    }
}

function stopAutoRefresh() {
    if (autoRefreshInterval) {
        clearInterval(autoRefreshInterval);
        autoRefreshInterval = null;
    }
}

// Load Data
async function loadData() {
    await Promise.all([
        loadFlows(),
        loadRuns(),
        updateStats()
    ]);
}

async function loadFlows() {
    try {
        const response = await fetch(`${API_BASE}/flows`);
        const data = await response.json();
        flows = data.flows || [];
        renderFlows();
        updateFlowSelect();
    } catch (error) {
        console.error('Error loading flows:', error);
    }
}

async function loadRuns() {
    try {
        const response = await fetch(`${API_BASE}/runs`);
        const data = await response.json();
        runs = data.runs || [];
        renderRuns();
    } catch (error) {
        console.error('Error loading runs:', error);
    }
}

async function updateStats() {
    const totalRuns = runs.length;
    const passedRuns = runs.filter(r => r.status === 'passed').length;
    const successRate = totalRuns > 0 ? Math.round((passedRuns / totalRuns) * 100) : 0;

    // Calculate time saved (assume 5 minutes per manual test)
    const timeSavedMinutes = totalRuns * 5;
    const hours = Math.floor(timeSavedMinutes / 60);
    const minutes = timeSavedMinutes % 60;

    // Update overview stats
    document.getElementById('overview-flow-runs').textContent = totalRuns;
    document.getElementById('overview-pass-rate').textContent = `${successRate}%`;
    document.getElementById('overview-time-saved').textContent = `${hours}h ${minutes}m`;
    document.getElementById('overview-active-members').textContent = '1';
    document.getElementById('overview-flows-created').textContent = flows.length;

    // Update usage
    document.getElementById('usage-current').textContent = totalRuns * 10; // 10 actions per run

    // Update charts
    updateRunsOverTimeChart();
    updateUsageChart();
}

// Render Functions
function renderFlows() {
    const flowsGrid = document.getElementById('flows-grid');

    if (flows.length === 0) {
        flowsGrid.innerHTML = `
            <div class="empty-state" style="grid-column: 1 / -1;">
                <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1">
                    <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                    <polyline points="14 2 14 8 20 8"></polyline>
                </svg>
                <h3>No flows yet</h3>
                <p>Create your first test automation flow</p>
            </div>
        `;
        return;
    }

    flowsGrid.innerHTML = flows.map(flow => `
        <div class="flow-card">
            <div class="flow-card-header">
                <div>
                    <div class="flow-card-title">${escapeHtml(flow.name)}</div>
                </div>
                <span class="badge badge-${flow.status}">${flow.status}</span>
            </div>
            <div class="flow-card-desc">
                ${escapeHtml(flow.instructions.substring(0, 120))}${flow.instructions.length > 120 ? '...' : ''}
            </div>
            <div class="flow-card-footer">
                <div class="flow-card-meta">
                    Created ${formatDate(flow.created_at)}
                </div>
                <button class="btn-run" onclick="runFlow('${flow.id}')">
                    <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor">
                        <polygon points="5 3 19 12 5 21 5 3"></polygon>
                    </svg>
                    Run
                </button>
            </div>
        </div>
    `).join('');
}

function renderRuns() {
    const runsList = document.getElementById('runs-list');

    let filteredRuns = runs;
    if (currentFilter !== 'all') {
        filteredRuns = runs.filter(r => r.status === currentFilter);
    }

    if (filteredRuns.length === 0) {
        runsList.innerHTML = `
            <div class="empty-state">
                <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1">
                    <polygon points="5 3 19 12 5 21 5 3"></polygon>
                </svg>
                <h3>No test runs found</h3>
                <p>Start a test run to see results here</p>
            </div>
        `;
        return;
    }

    runsList.innerHTML = filteredRuns.map(run => {
        const flow = flows.find(f => f.id === run.flow_id);
        const flowName = flow ? flow.name : 'Unknown Flow';

        return `
            <div class="run-item" onclick="showRunDetails('${run.id}')">
                <div class="run-icon">
                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"></path>
                    </svg>
                </div>
                <div class="run-info">
                    <div class="run-title">
                        ${escapeHtml(flowName)}
                        ${run.status === 'running' ? '<span class="badge badge-running">Running</span>' : ''}
                    </div>
                    <div class="run-meta">
                        <div class="run-meta-item">
                            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                                <circle cx="12" cy="12" r="10"></circle>
                                <polyline points="12 6 12 12 16 14"></polyline>
                            </svg>
                            ${formatDate(run.started_at)}
                        </div>
                        <div class="run-meta-item">
                            ⏱️ ${run.duration}
                        </div>
                    </div>
                </div>
                <div class="run-status">
                    <span class="badge badge-${run.status}">
                        <span class="status-dot ${run.status}"></span>
                        ${run.status}
                    </span>
                </div>
            </div>
        `;
    }).join('');
}

// Filters
function initFilters() {
    const filterTags = document.querySelectorAll('.filter-tag');

    filterTags.forEach(tag => {
        tag.addEventListener('click', () => {
            filterTags.forEach(t => t.classList.remove('active'));
            tag.classList.add('active');

            currentFilter = tag.dataset.filter;
            renderRuns();
        });
    });

    // Set default active filter
    document.querySelector('.filter-tag[data-filter="all"]').classList.add('active');
}

// Forms
function initForms() {
    // Create Flow Form
    document.getElementById('create-flow-form').addEventListener('submit', async (e) => {
        e.preventDefault();

        const name = document.getElementById('flow-name').value;
        const instructions = document.getElementById('flow-instructions').value;

        try {
            const response = await fetch(`${API_BASE}/flows`, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ name, instructions })
            });

            if (response.ok) {
                closeModal('create-flow-modal');
                document.getElementById('create-flow-form').reset();
                await loadFlows();
                showNotification('Flow created successfully!', 'success');
            }
        } catch (error) {
            showNotification('Error creating flow: ' + error.message, 'error');
        }
    });

    // Create Run Form
    document.getElementById('create-run-form').addEventListener('submit', async (e) => {
        e.preventDefault();

        const flowId = document.getElementById('run-flow-select').value;

        if (!flowId) {
            showNotification('Please select a flow', 'error');
            return;
        }

        try {
            const response = await fetch(`${API_BASE}/flows/${flowId}/run`, {
                method: 'POST'
            });

            if (response.ok) {
                closeModal('create-run-modal');
                document.getElementById('create-run-form').reset();
                await loadRuns();
                showNotification('Test run started!', 'success');

                // Switch to runs page
                document.querySelector('.nav-item[data-page="runs"]').click();
            }
        } catch (error) {
            showNotification('Error starting run: ' + error.message, 'error');
        }
    });
}

// Modal Functions
function showCreateFlowModal() {
    document.getElementById('create-flow-modal').classList.add('active');
}

function showCreateRunModal() {
    document.getElementById('create-run-modal').classList.add('active');
}

function closeModal(modalId) {
    document.getElementById(modalId).classList.remove('active');
}

function showRunDetails(runId) {
    const run = runs.find(r => r.id === runId);
    if (!run) return;

    const flow = flows.find(f => f.id === run.flow_id);
    const flowName = flow ? flow.name : 'Unknown Flow';

    document.getElementById('run-detail-title').textContent = flowName;
    document.getElementById('run-detail-content').innerHTML = `
        <div style="padding: 24px;">
            <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; margin-bottom: 24px;">
                <div>
                    <div style="font-size: 12px; color: var(--text-secondary); margin-bottom: 4px;">Status</div>
                    <span class="badge badge-${run.status}">${run.status}</span>
                </div>
                <div>
                    <div style="font-size: 12px; color: var(--text-secondary); margin-bottom: 4px;">Duration</div>
                    <div style="font-weight: 600;">${run.duration}</div>
                </div>
                <div>
                    <div style="font-size: 12px; color: var(--text-secondary); margin-bottom: 4px;">Started At</div>
                    <div style="font-weight: 600;">${formatDate(run.started_at)}</div>
                </div>
                <div>
                    <div style="font-size: 12px; color: var(--text-secondary); margin-bottom: 4px;">Flow ID</div>
                    <div style="font-family: monospace; font-size: 12px;">${run.flow_id}</div>
                </div>
            </div>

            ${flow ? `
                <div style="background: var(--bg-secondary); padding: 16px; border-radius: 8px;">
                    <div style="font-weight: 600; margin-bottom: 8px;">Test Instructions</div>
                    <pre style="white-space: pre-wrap; font-size: 13px; line-height: 1.6;">${escapeHtml(flow.instructions)}</pre>
                </div>
            ` : ''}
        </div>
    `;

    document.getElementById('run-detail-modal').classList.add('active');
}

function updateFlowSelect() {
    const select = document.getElementById('run-flow-select');
    select.innerHTML = '<option value="">Choose a flow...</option>' +
        flows.map(flow => `<option value="${flow.id}">${escapeHtml(flow.name)}</option>`).join('');
}

// Run Flow
async function runFlow(flowId) {
    try {
        const response = await fetch(`${API_BASE}/flows/${flowId}/run`, {
            method: 'POST'
        });

        if (response.ok) {
            await loadRuns();
            showNotification('Test run started!', 'success');

            // Switch to runs page
            document.querySelector('.nav-item[data-page="runs"]').click();
        }
    } catch (error) {
        showNotification('Error starting run: ' + error.message, 'error');
    }
}

// Utility Functions
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatDate(dateString) {
    const date = new Date(dateString);
    const now = new Date();
    const diff = now - date;

    const seconds = Math.floor(diff / 1000);
    const minutes = Math.floor(seconds / 60);
    const hours = Math.floor(minutes / 60);
    const days = Math.floor(hours / 24);

    if (seconds < 60) return 'Just now';
    if (minutes < 60) return `${minutes}m ago`;
    if (hours < 24) return `${hours}h ago`;
    if (days < 7) return `${days}d ago`;

    return date.toLocaleDateString('en-US', {
        month: 'short',
        day: 'numeric',
        year: date.getFullYear() !== now.getFullYear() ? 'numeric' : undefined
    });
}

function showNotification(message, type = 'info') {
    // Simple notification - you can enhance this with a toast library
    alert(message);
}

// Initialize Charts
function initCharts() {
    // Runs Over Time Chart
    const runsCtx = document.getElementById('runsOverTimeChart');
    if (runsCtx) {
        runsOverTimeChart = new Chart(runsCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [
                    {
                        label: 'Passed',
                        data: [],
                        borderColor: '#10B981',
                        backgroundColor: 'rgba(16, 185, 129, 0.1)',
                        tension: 0.4,
                        fill: true
                    },
                    {
                        label: 'Failed',
                        data: [],
                        borderColor: '#EF4444',
                        backgroundColor: 'rgba(239, 68, 68, 0.1)',
                        tension: 0.4,
                        fill: true
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: {
                            precision: 0
                        }
                    }
                }
            }
        });
    }

    // Usage Chart
    const usageCtx = document.getElementById('usageChart');
    if (usageCtx) {
        usageChart = new Chart(usageCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Actions Used',
                    data: [],
                    borderColor: '#5E5ADB',
                    backgroundColor: 'rgba(94, 90, 219, 0.1)',
                    tension: 0.4,
                    fill: true
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 10000,
                        ticks: {
                            callback: function(value) {
                                return value.toLocaleString();
                            }
                        }
                    }
                }
            }
        });
    }
}

function updateRunsOverTimeChart() {
    if (!runsOverTimeChart) return;

    // Generate last 30 days
    const days = 30;
    const labels = [];
    const passedData = [];
    const failedData = [];

    const now = new Date();
    for (let i = days - 1; i >= 0; i--) {
        const date = new Date(now);
        date.setDate(date.getDate() - i);
        const dateStr = date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
        labels.push(dateStr);

        // Simulate data - in real app, aggregate from actual runs
        const dayRuns = runs.filter(r => {
            const runDate = new Date(r.started_at);
            return runDate.toDateString() === date.toDateString();
        });

        passedData.push(dayRuns.filter(r => r.status === 'passed').length);
        failedData.push(dayRuns.filter(r => r.status === 'failed').length);
    }

    runsOverTimeChart.data.labels = labels;
    runsOverTimeChart.data.datasets[0].data = passedData;
    runsOverTimeChart.data.datasets[1].data = failedData;
    runsOverTimeChart.update();
}

function updateUsageChart() {
    if (!usageChart) return;

    // Generate current month data
    const daysInMonth = new Date().getDate();
    const labels = [];
    const data = [];

    for (let i = 1; i <= daysInMonth; i++) {
        labels.push(`${i} ${new Date().toLocaleDateString('en-US', { month: 'short' })}`);

        // Calculate cumulative usage
        const dayRuns = runs.filter(r => {
            const runDate = new Date(r.started_at);
            return runDate.getDate() <= i && runDate.getMonth() === new Date().getMonth();
        });
        data.push(dayRuns.length * 10); // 10 actions per run
    }

    usageChart.data.labels = labels;
    usageChart.data.datasets[0].data = data;
    usageChart.update();
}

// ==================== MOBILE TESTING ====================

let uploadedApkPath = null;
let currentApkInfo = null;

// Load saved APK info on page load
document.addEventListener('DOMContentLoaded', () => {
    loadSavedApkInfo();
});

// Handle APK file upload with progress tracking
document.getElementById('apk-file-input').addEventListener('change', (e) => {
    const file = e.target.files[0];
    if (!file) return;

    // Validate file
    if (!file.name.endsWith('.apk')) {
        showNotification('Please select a valid APK file', 'error');
        e.target.value = '';
        return;
    }

    // Show upload progress UI
    document.getElementById('upload-placeholder').style.display = 'none';
    document.getElementById('upload-progress-container').style.display = 'block';
    document.getElementById('upload-filename').textContent = file.name;
    document.getElementById('upload-status').textContent = 'Uploading...';

    // Update device status
    document.getElementById('device-status-dot').classList.add('active');
    document.getElementById('device-status-text').textContent = 'Uploading APK...';

    // Create FormData
    const formData = new FormData();
    formData.append('file', file);

    // Use XMLHttpRequest for progress tracking
    const xhr = new XMLHttpRequest();
    let startTime = Date.now();

    // Track upload progress
    xhr.upload.addEventListener('progress', (event) => {
        if (event.lengthComputable) {
            const percentComplete = Math.round((event.loaded / event.total) * 100);
            const elapsedTime = (Date.now() - startTime) / 1000; // seconds
            const uploadSpeed = event.loaded / elapsedTime; // bytes per second

            // Update progress bar
            document.getElementById('upload-progress-bar').style.width = percentComplete + '%';
            document.getElementById('upload-progress-percent').textContent = percentComplete + '%';

            // Calculate and show upload speed
            const speedMB = (uploadSpeed / (1024 * 1024)).toFixed(2);
            document.getElementById('upload-progress-speed').textContent = `${speedMB} MB/s`;

            // Update status text
            if (percentComplete < 100) {
                const remainingBytes = event.total - event.loaded;
                const remainingTime = Math.ceil(remainingBytes / uploadSpeed);
                document.getElementById('upload-status').textContent =
                    `Uploading... ${remainingTime}s remaining`;
            }
        }
    });

    // Handle upload complete
    xhr.addEventListener('load', () => {
        if (xhr.status === 200) {
            try {
                const result = JSON.parse(xhr.responseText);

                if (result.success) {
                    // Update progress UI
                    document.getElementById('upload-status').textContent = 'Installing app...';
                    document.getElementById('device-status-text').textContent = 'Installing app...';

                    uploadedApkPath = result.path;

                    // Save APK info to localStorage
                    currentApkInfo = {
                        filename: result.filename,
                        path: result.path,
                        size: result.size,
                        uploadDate: new Date().toISOString()
                    };
                    saveApkInfo(currentApkInfo);

                    // Hide progress, show current APK
                    setTimeout(() => {
                        document.getElementById('upload-progress-container').style.display = 'none';
                        document.getElementById('upload-placeholder').style.display = 'block';
                        showCurrentApk(currentApkInfo);

                        // Check if app was launched
                        if (result.app_launched) {
                            showNotification('APK uploaded and app launched! See the first screen on the right →', 'success');
                            document.getElementById('device-status-text').textContent = 'App ready - showing first screen';
                            showLiveDeviceScreen();
                        } else {
                            showNotification(result.message || 'APK uploaded successfully!', 'success');
                            document.getElementById('device-status-text').textContent = 'Ready to test';
                        }

                        document.getElementById('device-status-dot').classList.remove('active');
                    }, 500);
                } else {
                    handleUploadError(result.error || 'Upload failed');
                }
            } catch (error) {
                handleUploadError('Failed to parse server response');
            }
        } else {
            handleUploadError(`Server error: ${xhr.status} ${xhr.statusText}`);
        }

        // Reset file input
        e.target.value = '';
    });

    // Handle errors
    xhr.addEventListener('error', () => {
        handleUploadError('Network error during upload');
        e.target.value = '';
    });

    // Handle timeout
    xhr.addEventListener('timeout', () => {
        handleUploadError('Upload timeout - file too large or connection slow');
        e.target.value = '';
    });

    // Configure and send request
    xhr.timeout = 600000; // 10 minutes timeout for large files
    xhr.open('POST', `${API_BASE}/upload-apk`);
    xhr.send(formData);
});

// Helper function to handle upload errors
function handleUploadError(message) {
    showNotification('Error uploading APK: ' + message, 'error');
    document.getElementById('device-status-dot').classList.remove('active');
    document.getElementById('device-status-text').textContent = 'Upload failed';

    // Reset UI
    document.getElementById('upload-progress-container').style.display = 'none';
    document.getElementById('upload-placeholder').style.display = 'block';
    document.getElementById('upload-progress-bar').style.width = '0%';
}

// APK Management Functions
function saveApkInfo(info) {
    localStorage.setItem('currentApk', JSON.stringify(info));
}

function loadSavedApkInfo() {
    const saved = localStorage.getItem('currentApk');
    if (saved) {
        currentApkInfo = JSON.parse(saved);
        uploadedApkPath = currentApkInfo.path;
        showCurrentApk(currentApkInfo);
    }
}

function showCurrentApk(info) {
    // Hide upload area, show current APK display
    document.getElementById('apk-upload-area').style.display = 'none';
    document.getElementById('current-apk-display').style.display = 'block';

    // Set APK details
    document.getElementById('current-apk-name').textContent = info.filename;
    document.getElementById('current-apk-size').textContent = formatBytes(info.size);

    // Format date
    const uploadDate = new Date(info.uploadDate);
    const now = new Date();
    const diffDays = Math.floor((now - uploadDate) / (1000 * 60 * 60 * 24));

    let dateText;
    if (diffDays === 0) {
        dateText = 'Uploaded today';
    } else if (diffDays === 1) {
        dateText = 'Uploaded yesterday';
    } else if (diffDays < 7) {
        dateText = `Uploaded ${diffDays} days ago`;
    } else {
        dateText = `Uploaded ${uploadDate.toLocaleDateString()}`;
    }
    document.getElementById('current-apk-date').textContent = dateText;
}

function replaceAPK() {
    // Trigger file upload
    document.getElementById('apk-file-input').click();
}

function clearAPK() {
    if (!confirm('Are you sure you want to remove the current APK?\n\nYou will need to upload a new APK to run tests.')) {
        return;
    }

    // Clear state
    uploadedApkPath = null;
    currentApkInfo = null;
    localStorage.removeItem('currentApk');

    // Hide current APK, show upload area
    document.getElementById('current-apk-display').style.display = 'none';
    document.getElementById('apk-upload-area').style.display = 'block';

    // Reset device status
    document.getElementById('device-status-text').textContent = 'Ready to test';

    showNotification('APK removed. Upload a new APK to continue testing.', 'info');
}

async function startMobileTest() {
    if (!uploadedApkPath) {
        showNotification('Please upload an APK file first', 'error');
        return;
    }

    const instructions = document.getElementById('mobile-test-instructions').value;
    if (!instructions.trim()) {
        showNotification('Please enter test instructions', 'error');
        return;
    }

    // Open execution view in full screen
    openExecutionView(instructions);

    try {
        const response = await fetch(`${API_BASE}/mobile-test/run`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                apk_path: uploadedApkPath,
                instructions: instructions,
                test_name: 'Mobile Test ' + new Date().toLocaleString()
            })
        });

        const result = await response.json();

        if (result.success) {
            // Update final status
            updateExecutionStatus('passed', result.total_duration);

            // Show all steps
            if (result.steps) {
                result.steps.forEach(step => {
                    updateExecutionStep(step);
                });
            }
        } else {
            updateExecutionStatus('failed');
        }
    } catch (error) {
        updateExecutionStatus('failed');
        showNotification('Error running test: ' + error.message, 'error');
    }
}

// ==================== EXECUTION VIEW ====================

let executionStartTime = null;
let executionTimer = null;

function openExecutionView(instructions) {
    // Parse instructions to get steps
    const parser = { parse: (text) => text.split('\n').filter(l => l.trim()).map((l, i) => ({
        step: i + 1,
        description: l.replace(/^\d+[\.\)]\s*/, ''),
        status: 'pending'
    }))};
    const steps = parser.parse(instructions);

    // Show execution page
    document.getElementById('execution-view-page').style.display = 'flex';

    // Set test name
    document.getElementById('execution-test-name').textContent = 'Mobile Test Execution';

    // Set total steps
    document.getElementById('steps-total').textContent = steps.length;
    document.getElementById('steps-completed').textContent = '0';

    // Load live device screen with proper URL
    // Add autoconnect and resize parameters for better display
    const deviceIframe = document.getElementById('execution-device-iframe');
    deviceIframe.src = `${NOVNC_URL}/?autoconnect=1&resize=scale&quality=9`;

    // Check if device is reachable
    checkDeviceConnection();

    // Initialize steps
    const stepsList = document.getElementById('execution-steps-list');
    stepsList.innerHTML = steps.map(step => `
        <div class="execution-step pending" data-step="${step.step}">
            <div class="execution-step-header">
                <div class="execution-step-number">${step.step}</div>
                <div class="execution-step-title">${step.description}</div>
                <div class="execution-step-time">-</div>
            </div>
        </div>
    `).join('');

    // Start timer
    executionStartTime = Date.now();
    startExecutionTimer();

    // Update status
    document.getElementById('execution-status-badge').textContent = 'Running';
    document.getElementById('execution-status-badge').className = 'status-badge';
}

function checkDeviceConnection() {
    // Check if noVNC is accessible
    fetch(`${NOVNC_URL}`)
        .then(response => {
            if (!response.ok) {
                showDeviceConnectionError();
            }
        })
        .catch(error => {
            showDeviceConnectionError();
        });
}

function showDeviceConnectionError() {
    const devicePanel = document.querySelector('.execution-device-screen');
    const iframe = document.getElementById('execution-device-iframe');

    // Hide iframe and show error
    iframe.style.display = 'none';

    const errorDiv = document.createElement('div');
    errorDiv.className = 'device-connection-error';
    errorDiv.innerHTML = `
        <div style="text-align: center; color: white; padding: 40px;">
            <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1" style="margin-bottom: 16px; opacity: 0.5;">
                <circle cx="12" cy="12" r="10"></circle>
                <line x1="12" y1="8" x2="12" y2="12"></line>
                <line x1="12" y1="16" x2="12.01" y2="16"></line>
            </svg>
            <h3 style="margin-bottom: 8px;">Android Emulator Not Connected</h3>
            <p style="color: rgba(255,255,255,0.7); margin-bottom: 20px; font-size: 14px;">
                Make sure Docker is running and the Android emulator container is started.
            </p>
            <div style="background: rgba(255,255,255,0.1); padding: 12px; border-radius: 8px; font-family: monospace; font-size: 12px; text-align: left; max-width: 400px; margin: 0 auto;">
                <div style="margin-bottom: 8px;">To start the emulator:</div>
                <div style="color: #10B981;">$ docker-compose up -d</div>
                <div style="margin-top: 8px; color: rgba(255,255,255,0.6);">Wait 2-3 minutes for Android to boot</div>
            </div>
            <button onclick="retryDeviceConnection()" style="margin-top: 20px; background: white; color: black; border: none; padding: 10px 20px; border-radius: 8px; cursor: pointer; font-weight: 500;">
                Retry Connection
            </button>
        </div>
    `;

    devicePanel.appendChild(errorDiv);
}

function retryDeviceConnection() {
    // Remove error message
    const errorDiv = document.querySelector('.device-connection-error');
    if (errorDiv) {
        errorDiv.remove();
    }

    // Show iframe again
    const iframe = document.getElementById('execution-device-iframe');
    iframe.style.display = 'block';
    iframe.src = `${NOVNC_URL}/?autoconnect=1&resize=scale&quality=9`;

    // Check connection again
    setTimeout(checkDeviceConnection, 2000);
}

function updateExecutionStep(stepInfo) {
    const stepEl = document.querySelector(`.execution-step[data-step="${stepInfo.step}"]`);
    if (!stepEl) return;

    // Update status
    stepEl.className = `execution-step ${stepInfo.status}`;

    // Update time
    const timeEl = stepEl.querySelector('.execution-step-time');
    if (timeEl && stepInfo.duration) {
        timeEl.textContent = stepInfo.duration;
    }

    // Add message if exists
    if (stepInfo.message) {
        let msgEl = stepEl.querySelector('.execution-step-message');
        if (!msgEl) {
            msgEl = document.createElement('div');
            msgEl.className = 'execution-step-message';
            stepEl.appendChild(msgEl);
        }
        msgEl.textContent = stepInfo.message;
    }

    // Update completed count
    const completed = document.querySelectorAll('.execution-step.success').length;
    document.getElementById('steps-completed').textContent = completed;

    // Auto-scroll to current step
    stepEl.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}

function updateExecutionStatus(status, duration) {
    const badge = document.getElementById('execution-status-badge');
    badge.textContent = status === 'passed' ? 'Passed' : status === 'failed' ? 'Failed' : 'Running';
    badge.className = `status-badge ${status}`;

    if (status !== 'running') {
        stopExecutionTimer();
    }
}

function startExecutionTimer() {
    executionTimer = setInterval(() => {
        const elapsed = Math.floor((Date.now() - executionStartTime) / 1000);
        const minutes = Math.floor(elapsed / 60);
        const seconds = elapsed % 60;
        document.getElementById('execution-timer').textContent =
            `${minutes}:${seconds.toString().padStart(2, '0')}`;
    }, 1000);
}

function stopExecutionTimer() {
    if (executionTimer) {
        clearInterval(executionTimer);
        executionTimer = null;
    }
}

function exitExecutionView() {
    // Stop timer
    stopExecutionTimer();

    // Hide execution page
    document.getElementById('execution-view-page').style.display = 'none';

    // Show notification
    showNotification('Test execution view closed', 'info');
}

function refreshExecutionScreen() {
    const iframe = document.getElementById('execution-device-iframe');
    iframe.src = iframe.src;
}

function takeExecutionScreenshot() {
    showNotification('Screenshot captured!', 'success');
}

function showLiveDeviceScreen() {
    const container = document.getElementById('device-screen-container');
    const placeholder = document.getElementById('screen-placeholder');

    // Hide placeholder
    if (placeholder) {
        placeholder.style.display = 'none';
    }

    // Create iframe for live view
    const iframe = document.createElement('iframe');
    iframe.src = `${NOVNC_URL}`;
    iframe.style.width = '100%';
    iframe.style.height = '100%';
    iframe.style.border = 'none';

    container.appendChild(iframe);
}

function refreshDeviceView() {
    const iframe = document.querySelector('#device-screen-container iframe');
    if (iframe) {
        iframe.src = iframe.src;
    }
}

function takeScreenshot() {
    showNotification('Screenshot saved!', 'success');
}

function openFullScreen() {
    window.open(`${NOVNC_URL}`, 'AndroidScreen', 'width=400,height=800');
}

function displayTestResults(steps) {
    const resultsDiv = document.getElementById('test-results');
    const stepsList = document.getElementById('test-steps-list');

    resultsDiv.style.display = 'block';
    stepsList.innerHTML = steps.map((step, index) => {
        const stepStatusClass = step.status || 'pending';
        const stepIcon = {
            'success': '✅',
            'failed': '❌',
            'running': '⏳',
            'error': '⚠️'
        }[stepStatusClass] || '⏳';

        return `
            <div class="test-step ${stepStatusClass}">
                <div class="step-number ${stepStatusClass}">${step.step || index + 1}</div>
                <div class="step-content">
                    <div class="step-description">${stepIcon} ${step.description || step}</div>
                    ${step.message ? `<div class="step-message">${step.message}</div>` : ''}
                </div>
                ${step.duration ? `<div class="step-duration">${step.duration}</div>` : ''}
            </div>
        `;
    }).join('');
}

// Real-time step update function
function updateStepStatus(stepInfo) {
    // Update individual step in real-time
    const stepsList = document.getElementById('test-steps-list');
    const existingStep = stepsList.querySelector(`[data-step="${stepInfo.step}"]`);

    const stepHTML = `
        <div class="test-step ${stepInfo.status}" data-step="${stepInfo.step}">
            <div class="step-number ${stepInfo.status}">${stepInfo.step}</div>
            <div class="step-content">
                <div class="step-description">
                    ${stepInfo.status === 'success' ? '✅' : stepInfo.status === 'failed' ? '❌' : '⏳'}
                    ${stepInfo.description}
                </div>
                ${stepInfo.message ? `<div class="step-message">${stepInfo.message}</div>` : ''}
            </div>
            ${stepInfo.duration ? `<div class="step-duration">${stepInfo.duration}</div>` : ''}
        </div>
    `;

    if (existingStep) {
        existingStep.outerHTML = stepHTML;
    } else {
        stepsList.innerHTML += stepHTML;
    }

    // Auto-scroll to latest step
    stepsList.scrollTop = stepsList.scrollHeight;
}

function formatBytes(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// ==================== PREVIEW ACTIONS ====================

async function previewActions() {
    const instructions = document.getElementById('mobile-test-instructions').value;
    if (!instructions.trim()) {
        showNotification('Please enter test instructions first', 'error');
        return;
    }

    document.getElementById('preview-actions-btn').disabled = true;
    document.getElementById('preview-actions-btn').textContent = '⏳ Parsing...';

    try {
        const response = await fetch(`${API_BASE}/mobile-test/parse-instructions`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ instructions })
        });

        const result = await response.json();

        if (result.success) {
            displayParsedActions(result.actions);
            showNotification(`✅ Parsed ${result.total_steps} steps successfully!`, 'success');
        } else {
            showNotification('Failed to parse instructions', 'error');
        }
    } catch (error) {
        showNotification('Error parsing instructions: ' + error.message, 'error');
    } finally {
        document.getElementById('preview-actions-btn').disabled = false;
        document.getElementById('preview-actions-btn').innerHTML = `
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"></path>
                <circle cx="12" cy="12" r="3"></circle>
            </svg>
            Preview Steps
        `;
    }
}

function displayParsedActions(actions) {
    const actionsDiv = document.getElementById('agent-actions');
    const actionsList = document.getElementById('parsed-actions-list');

    actionsDiv.style.display = 'block';

    actionsList.innerHTML = actions.map((action, index) => {
        const actionTypeIcons = {
            'launch_app': '🚀',
            'click': '👆',
            'input': '⌨️',
            'verify': '✅',
            'wait': '⏱️',
            'swipe': '👉',
            'back': '◀️',
            'unknown': '❓'
        };

        const icon = actionTypeIcons[action.type] || '📋';

        return `
            <div class="action-item">
                <div class="action-number">${index + 1}</div>
                <div class="action-content">
                    <div class="action-description">${icon} ${action.description}</div>
                    <div class="action-original">${escapeHtml(action.original)}</div>
                </div>
            </div>
        `;
    }).join('');
}

// Close modal on outside click
document.querySelectorAll('.modal').forEach(modal => {
    modal.addEventListener('click', (e) => {
        if (e.target === modal) {
            modal.classList.remove('active');
        }
    });
});
