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
    setupEventListeners();
    setDefaultDates();
});

function setupEventListeners() {
    // Login
    document.getElementById('loginBtn').addEventListener('click', handleLogin);
    document.getElementById('facultyId').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleLogin();
    });
    document.getElementById('facultyPin').addEventListener('keypress', (e) => {
        if (e.key === 'Enter') handleLogin();
    });
    
    // Dashboard
    document.getElementById('logoutBtn').addEventListener('click', handleLogout);
    document.getElementById('applyFiltersBtn').addEventListener('click', applyFilters);
    document.getElementById('clearFiltersBtn').addEventListener('click', clearFilters);
    document.getElementById('exportBtn').addEventListener('click', exportToCSV);
    document.getElementById('refreshBtn').addEventListener('click', refreshRecords);
    
    // Pagination
    document.getElementById('prevPageBtn').addEventListener('click', () => changePage(-1));
    document.getElementById('nextPageBtn').addEventListener('click', () => changePage(1));
}

function setDefaultDates() {
    const today = new Date();
    const todayStr = today.toISOString().split('T')[0];
    document.getElementById('dateFrom').value = todayStr;
    document.getElementById('dateTo').value = todayStr;
}

// ==========================================
// UI Helper Functions
// ==========================================

function showScreen(screenId) {
    document.querySelectorAll('.screen').forEach(screen => {
        screen.classList.remove('active');
    });
    const targetScreen = document.getElementById(screenId);
    if (targetScreen) {
        targetScreen.classList.add('active');
    }
}

function showLoading(message = 'Loading...') {
    const overlay = document.getElementById('loadingOverlay');
    const text = document.getElementById('loadingText');
    text.textContent = message;
    overlay.classList.add('show');
}

function hideLoading() {
    const overlay = document.getElementById('loadingOverlay');
    overlay.classList.remove('show');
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
    const facultyId = document.getElementById('facultyId').value.trim();
    const facultyPin = document.getElementById('facultyPin').value.trim();
    
    if (!facultyId || !facultyPin) {
        showStatus('loginStatus', 'Please enter both Faculty ID and PIN', 'error');
        return;
    }
    
    hideStatus('loginStatus');
    showLoading('Authenticating...');
    
    try {
        // For demo purposes - simulate API call
        await simulateDelay(1000);
        
        // Mock authentication
        if (facultyId === 'FAC001' && facultyPin === '1234') {
            facultyState.faculty_id = facultyId;
            facultyState.faculty_name = 'Dr. Sarah Johnson';
            facultyState.auth_token = 'mock_token_' + Date.now();
            
            hideLoading();
            document.getElementById('facultyName').textContent = `Welcome, ${facultyState.faculty_name}`;
            showScreen('dashboardScreen');
            await loadDashboardData();
        } else {
            hideLoading();
            showStatus('loginStatus', 'Invalid credentials. Try FAC001 / 1234', 'error');
        }
    } catch (error) {
        hideLoading();
        showStatus('loginStatus', 'Login failed. Please try again.', 'error');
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
