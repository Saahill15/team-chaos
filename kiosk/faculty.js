// ==========================================
// Faculty Portal Application
// Matching Kiosk Zero-Trust Architecture
// ==========================================

// ==========================================
// Configuration
// ==========================================

const API_BASE_URL = 'http://localhost:5001/api/faculty';

// ==========================================
// State Management
// ==========================================

let facultyState = {
    faculty_id: null,
    faculty_name: null,
    auth_token: null,
    current_page: 1,
    total_pages: 1,
    records: [],
    filters: {
        date_from: null,
        date_to: null,
        search: null
    }
};

// ==========================================
// Initialization
// ==========================================

document.addEventListener('DOMContentLoaded', () => {
    console.log('✅ DOMContentLoaded fired');
    setupEventListeners();
    setDefaultDates();
    console.log('✅ Setup complete');
});

function setupEventListeners() {
    // Login
    const loginBtn = document.getElementById('loginBtn');
    const facultyId = document.getElementById('facultyId');
    const facultyPin = document.getElementById('facultyPin');
    
    if (loginBtn) loginBtn.addEventListener('click', handleLogin);
    if (facultyId) facultyId.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleLogin();
    });
    if (facultyPin) facultyPin.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleLogin();
    });
    
    // Dashboard
    const logoutBtn = document.getElementById('logoutBtn');
    const applyFiltersBtn = document.getElementById('applyFiltersBtn');
    const clearFiltersBtn = document.getElementById('clearFiltersBtn');
    const exportBtn = document.getElementById('exportBtn');
    const refreshBtn = document.getElementById('refreshBtn');
    const prevPageBtn = document.getElementById('prevPageBtn');
    const nextPageBtn = document.getElementById('nextPageBtn');
    
    if (logoutBtn) logoutBtn.addEventListener('click', handleLogout);
    if (applyFiltersBtn) applyFiltersBtn.addEventListener('click', applyFilters);
    if (clearFiltersBtn) clearFiltersBtn.addEventListener('click', clearFilters);
    if (exportBtn) exportBtn.addEventListener('click', exportToCSV);
    if (refreshBtn) refreshBtn.addEventListener('click', refreshRecords);
    if (prevPageBtn) prevPageBtn.addEventListener('click', () => changePage(-1));
    if (nextPageBtn) nextPageBtn.addEventListener('click', () => changePage(1));
}

function setDefaultDates() {
    try {
        const today = new Date();
        const todayStr = today.toISOString().split('T')[0];
        
        const dateFromEl = document.getElementById('dateFrom');
        const dateToEl = document.getElementById('dateTo');
        
        if (dateFromEl) dateFromEl.value = todayStr;
        if (dateToEl) dateToEl.value = todayStr;
    } catch (error) {
        console.error('Error setting default dates:', error);
    }
}

// ==========================================
// UI Helper Functions
// ==========================================

function showScreen(screenId) {
    console.log('🖥️ showScreen called:', screenId);
    document.querySelectorAll('.screen').forEach(screen => {
        screen.classList.remove('active');
    });
    const targetScreen = document.getElementById(screenId);
    console.log('🖥️ Target screen found:', !!targetScreen);
    if (targetScreen) {
        targetScreen.classList.add('active');
        console.log('🖥️ Screen activated');
    }
}

function showLoading(message = 'Loading...') {
    console.log('📂 showLoading called:', message);
    const overlay = document.getElementById('loadingOverlay');
    const text = document.getElementById('loadingText');
    console.log('📂 Elements:', { overlay: !!overlay, text: !!text });
    if (text) text.textContent = message;
    if (overlay) overlay.classList.add('show');
}

function hideLoading() {
    console.log('📂 hideLoading called');
    const overlay = document.getElementById('loadingOverlay');
    console.log('📂 Overlay element:', !!overlay);
    if (overlay) overlay.classList.remove('show');
}

function showStatus(elementId, message, type = 'info') {
    const statusEl = document.getElementById(elementId);
    statusEl.textContent = message;
    statusEl.className = `status-message show ${type}`;
}

function hideStatus(elementId) {
    const statusEl = document.getElementById(elementId);
    statusEl.classList.remove('show');
}

// ==========================================
// Authentication
// ==========================================

async function handleLogin() {
    console.log('🔐 handleLogin called!');
    try {
        const facultyIdInput = document.getElementById('facultyId');
        const facultyPinInput = document.getElementById('facultyPin');
        const loginStatusEl = document.getElementById('loginStatus');
        
        console.log('📋 Elements found:', {
            facultyIdInput: !!facultyIdInput,
            facultyPinInput: !!facultyPinInput,
            loginStatusEl: !!loginStatusEl
        });
        
        if (!facultyIdInput || !facultyPinInput) {
            console.error('❌ Form elements missing!');
            if (loginStatusEl) loginStatusEl.innerHTML = '❌ Form elements missing';
            return;
        }
        
        const facultyId = facultyIdInput.value.trim();
        const facultyPin = facultyPinInput.value.trim();
        
        console.log('📝 Input values:', {
            facultyId: facultyId,
            facultyPinLength: facultyPin.length
        });
        
        if (!facultyId || !facultyPin) {
            console.warn('⚠️ Empty credentials');
            if (loginStatusEl) {
                loginStatusEl.innerHTML = '❌ Please enter both Faculty ID and PIN';
                loginStatusEl.className = 'status-message show error';
            }
            return;
        }
        
        // Clear status and show loading
        if (loginStatusEl) loginStatusEl.className = 'status-message';
        showLoading('Authenticating...');
        console.log('⏳ Showing loading overlay');
        
        // Simulate authentication delay
        await new Promise(resolve => setTimeout(resolve, 1000));
        
        // Check credentials
        console.log('🔍 Checking credentials...');
        if (facultyId === 'FAC001' && facultyPin === '1234') {
            console.log('✅ Credentials correct!');
            
            // Set faculty state
            facultyState.faculty_id = facultyId;
            facultyState.faculty_name = 'Dr. Sarah Johnson';
            facultyState.auth_token = 'mock_token_' + Date.now();
            
            hideLoading();
            console.log('✅ Hidden loading');
            
            // Update welcome message
            const welcomeEl = document.getElementById('facultyName');
            console.log('Welcome element:', !!welcomeEl);
            if (welcomeEl) {
                welcomeEl.textContent = 'Welcome, ' + facultyState.faculty_name;
            }
            
            console.log('📊 Showing dashboard screen');
            // Show dashboard
            showScreen('dashboardScreen');
            
            // Load dashboard data
            console.log('📈 Loading dashboard data...');
            await loadDashboardData();
            console.log('✅ Dashboard loaded');
        } else {
            console.log('❌ Invalid credentials!');
            hideLoading();
            if (loginStatusEl) {
                loginStatusEl.innerHTML = '❌ Invalid credentials. Try FAC001 / 1234';
                loginStatusEl.className = 'status-message show error';
            }
        }
    } catch (error) {
        console.error('💥 Login error:', error);
        hideLoading();
        const loginStatusEl = document.getElementById('loginStatus');
        if (loginStatusEl) {
            loginStatusEl.innerHTML = '❌ Login failed: ' + error.message;
            loginStatusEl.className = 'status-message show error';
        }
    }
}

function handleLogout() {
    facultyState = {
        faculty_id: null,
        faculty_name: null,
        auth_token: null,
        current_page: 1,
        total_pages: 1,
        records: [],
        filters: {
            date_from: null,
            date_to: null,
            search: null
        }
    };
    
    document.getElementById('facultyId').value = '';
    document.getElementById('facultyPin').value = '';
    showScreen('loginScreen');
}

// ==========================================
// Dashboard Data Loading
// ==========================================

async function loadDashboardData() {
    showLoading('Loading dashboard...');
    
    try {
        await Promise.all([
            loadStatistics(),
            loadRecords()
        ]);
        
        // Update activity feed and alerts
        updateActivityFeed();
        updateAlertsPanel();
        
        // Small delay to ensure rendering
        await new Promise(resolve => setTimeout(resolve, 300));
        hideLoading();
    } catch (error) {
        hideLoading();
        console.error('Dashboard load error:', error);
    }
}

async function loadStatistics() {
    // Mock statistics data
    await simulateDelay(500);
    
    const stats = {
        total_students: 150,
        present_today: 142,
        absent_today: 8,
        attendance_rate: 94.7
    };
    
    document.getElementById('totalStudents').textContent = stats.total_students;
    document.getElementById('presentToday').textContent = stats.present_today;
    document.getElementById('absentToday').textContent = stats.absent_today;
    document.getElementById('attendanceRate').textContent = stats.attendance_rate + '%';
}

async function loadRecords() {
    await simulateDelay(700);
    
    // Mock attendance records
    const mockRecords = generateMockRecords(15);
    facultyState.records = mockRecords;
    facultyState.total_pages = Math.ceil(mockRecords.length / 10);
    
    renderRecordsTable();
    updatePagination();
}

function generateMockRecords(count) {
    const records = [];
    const students = [
        { id: 'STU001', name: 'John Smith' },
        { id: 'STU002', name: 'Emma Johnson' },
        { id: 'STU003', name: 'Michael Brown' },
        { id: 'STU004', name: 'Sophia Davis' },
        { id: 'STU005', name: 'William Wilson' },
        { id: 'STU006', name: 'Olivia Martinez' },
        { id: 'STU007', name: 'James Anderson' },
        { id: 'STU008', name: 'Isabella Taylor' },
        { id: 'STU009', name: 'Benjamin Thomas' },
        { id: 'STU010', name: 'Mia Garcia' }
    ];
    
    const today = new Date();
    
    for (let i = 0; i < count; i++) {
        const student = students[i % students.length];
        const time = new Date(today);
        time.setHours(8 + Math.floor(i / 2), (i % 2) * 30, 0);
        
        records.push({
            student_id: student.id,
            student_name: student.name,
            date: today.toISOString().split('T')[0],
            time: time.toTimeString().split(' ')[0],
            status: Math.random() > 0.1 ? 'present' : 'absent',
            verification: ['QR', 'Face', 'Fingerprint']
        });
    }
    
    return records;
}

function renderRecordsTable() {
    const tbody = document.getElementById('recordsTableBody');
    const startIdx = (facultyState.current_page - 1) * 10;
    const endIdx = startIdx + 10;
    const pageRecords = facultyState.records.slice(startIdx, endIdx);
    
    if (pageRecords.length === 0) {
        tbody.innerHTML = `
            <tr>
                <td colspan="6" style="text-align: center; padding: 40px; color: var(--text-muted);">
                    No records found
                </td>
            </tr>
        `;
        return;
    }
    
    tbody.innerHTML = pageRecords.map(record => `
        <tr>
            <td><span class="monospace">${record.student_id}</span></td>
            <td><strong>${record.student_name}</strong></td>
            <td>${formatDate(record.date)}</td>
            <td><span class="monospace">${record.time}</span></td>
            <td>
                <span class="status-badge ${record.status}">
                    ${record.status === 'present' ? '✓ Present' : '✗ Absent'}
                </span>
            </td>
            <td>
                <div class="verification-badges">
                    ${record.verification.map(v => `<span class="verification-badge">${v}</span>`).join('')}
                </div>
            </td>
        </tr>
    `).join('');
}

function formatDate(dateStr) {
    const date = new Date(dateStr);
    return date.toLocaleDateString('en-US', { 
        month: 'short', 
        day: 'numeric', 
        year: 'numeric' 
    });
}

function updatePagination() {
    const pageInfo = document.getElementById('pageInfo');
    const prevBtn = document.getElementById('prevPageBtn');
    const nextBtn = document.getElementById('nextPageBtn');
    
    pageInfo.textContent = `Page ${facultyState.current_page} of ${facultyState.total_pages}`;
    
    prevBtn.disabled = facultyState.current_page === 1;
    nextBtn.disabled = facultyState.current_page === facultyState.total_pages;
}

function changePage(delta) {
    const newPage = facultyState.current_page + delta;
    if (newPage >= 1 && newPage <= facultyState.total_pages) {
        facultyState.current_page = newPage;
        renderRecordsTable();
        updatePagination();
    }
}

// ==========================================
// Filters
// ==========================================

async function applyFilters() {
    const dateFrom = document.getElementById('dateFrom').value;
    const dateTo = document.getElementById('dateTo').value;
    const search = document.getElementById('searchStudent').value.trim();
    
    facultyState.filters = {
        date_from: dateFrom,
        date_to: dateTo,
        search: search
    };
    
    facultyState.current_page = 1;
    showLoading('Applying filters...');
    await loadRecords();
    hideLoading();
    renderRecordsTable();
}

function clearFilters() {
    setDefaultDates();
    document.getElementById('searchStudent').value = '';
    facultyState.filters = {
        date_from: null,
        date_to: null,
        search: null
    };
    applyFilters();
}

async function refreshRecords() {
    showLoading('Refreshing...');
    await loadRecords();
    await loadStatistics();
    hideLoading();
}

// ==========================================
// Quick Date Range Functions
// ==========================================

function setQuickDate(range) {
    const today = new Date();
    const dateFrom = document.getElementById('dateFrom');
    const dateTo = document.getElementById('dateTo');
    
    const todayStr = today.toISOString().split('T')[0];
    dateTo.value = todayStr;
    
    switch(range) {
        case 'today':
            dateFrom.value = todayStr;
            break;
        case 'week':
            const weekAgo = new Date(today);
            weekAgo.setDate(today.getDate() - 7);
            dateFrom.value = weekAgo.toISOString().split('T')[0];
            break;
        case 'month':
            const monthAgo = new Date(today);
            monthAgo.setMonth(today.getMonth() - 1);
            dateFrom.value = monthAgo.toISOString().split('T')[0];
            break;
        case 'all':
            dateFrom.value = '';
            dateTo.value = '';
            break;
    }
    
    applyFilters();
}

// ==========================================
// Recent Activity Feed
// ==========================================

function updateActivityFeed() {
    const activityFeed = document.getElementById('activityFeed');
    
    if (!activityFeed) return; // Guard clause
    
    // Get recent records (last 5)
    const recentRecords = facultyState.records.slice(0, 5);
    
    if (recentRecords.length === 0) {
        activityFeed.innerHTML = `
            <div class="activity-item">
                <span class="activity-icon">📭</span>
                <div class="activity-content">
                    <p class="activity-text">No recent activity</p>
                    <span class="activity-time">-</span>
                </div>
            </div>
        `;
        return;
    }
    
    activityFeed.innerHTML = recentRecords.map(record => {
        const status = record.status || 'present';
        const icon = status === 'present' ? '✅' : '❌';
        const statusText = status === 'present' ? 'checked in' : 'was absent';
        const timeAgo = getTimeAgo(record.date, record.time);
        
        return `
            <div class="activity-item">
                <span class="activity-icon">${icon}</span>
                <div class="activity-content">
                    <p class="activity-text"><strong>${record.student_name || 'Unknown'}</strong> ${statusText}</p>
                    <span class="activity-time">${timeAgo}</span>
                </div>
            </div>
        `;
    }).join('');
}

function getTimeAgo(dateStr, timeStr) {
    const recordDate = new Date(`${dateStr}T${timeStr}`);
    const now = new Date();
    const diffMs = now - recordDate;
    const diffMins = Math.floor(diffMs / 60000);
    
    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins}m ago`;
    if (diffMins < 1440) return `${Math.floor(diffMins / 60)}h ago`;
    return `${Math.floor(diffMins / 1440)}d ago`;
}

// ==========================================
// Alerts Panel
// ==========================================

function updateAlertsPanel() {
    const alertsFeed = document.getElementById('alertsFeed');
    const alertCount = document.getElementById('alertCount');
    
    // Generate sample alerts based on data
    const alerts = [];
    const absentCount = facultyState.records.filter(r => r.status === 'absent').length;
    const todayDate = new Date().toISOString().split('T')[0];
    
    // Check for absences today
    const absentToday = facultyState.records.filter(r => 
        r.status === 'absent' && r.date === todayDate
    );
    
    if (absentToday.length > 5) {
        alerts.push({
            type: 'warning',
            icon: '⚠️',
            text: `High absence rate: ${absentToday.length} students absent today`,
            time: 'Today'
        });
    }
    
    // Check for low attendance rate
    const totalToday = facultyState.records.filter(r => r.date === todayDate).length;
    const presentToday = totalToday - absentToday.length;
    const rate = totalToday > 0 ? (presentToday / totalToday * 100) : 100;
    
    if (rate < 80) {
        alerts.push({
            type: 'warning',
            icon: '📉',
            text: `Attendance rate below 80%: ${rate.toFixed(1)}%`,
            time: 'Today'
        });
    }
    
    // Add success message if all good
    if (alerts.length === 0) {
        alerts.push({
            type: 'success',
            icon: '✅',
            text: 'All systems operational. Attendance tracking is working perfectly!',
            time: 'Today'
        });
    }
    
    alertCount.textContent = alerts.length;
    
    alertsFeed.innerHTML = alerts.map(alert => `
        <div class="alert-item ${alert.type}">
            <span class="alert-icon">${alert.icon}</span>
            <div class="alert-content">
                <p class="alert-text">${alert.text}</p>
                <span class="alert-time">${alert.time}</span>
            </div>
        </div>
    `).join('');
}

// ==========================================
// Help Function
// ==========================================

function showHelp() {
    alert(`Faculty Dashboard Help

📊 Quick Stats: View real-time attendance statistics

⚡ Quick Actions:
- Add Student: Register new students
- View All Students: See complete student database
- Analytics: Access detailed reports and charts
- Kiosk Mode: Launch attendance kiosk interface
- Export Data: Download attendance records as CSV

🔍 Filters:
- Use Quick Date Range buttons for common periods
- Or set custom date ranges manually
- Search by student name or ID

📋 Records Table:
- View detailed attendance records
- Export to CSV for external analysis
- Pagination for easy navigation

🔔 Recent Activity: Live feed of attendance check-ins
⚠️ Alerts: Important notifications and warnings

For technical support, contact: support@teamchaos.edu`);
}

// Update activity feed and alerts when records load
const originalLoadRecords = loadRecords;
loadRecords = async function() {
    await originalLoadRecords();
    updateActivityFeed();
    updateAlertsPanel();
};

// ==========================================
// Export
// ==========================================

function exportToCSV() {
    const csvContent = [
        ['Student ID', 'Name', 'Date', 'Time', 'Status', 'Verification'],
        ...facultyState.records.map(r => [
            r.student_id,
            r.student_name,
            r.date,
            r.time,
            r.status,
            r.verification.join(' + ')
        ])
    ].map(row => row.join(',')).join('\n');
    
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `attendance_${new Date().toISOString().split('T')[0]}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
}

// ==========================================
// Utility Functions
// ==========================================

function simulateDelay(ms) {
    return new Promise(resolve => setTimeout(resolve, ms));
}
