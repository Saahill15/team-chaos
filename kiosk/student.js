/* ==========================================
   Student Portal JavaScript
   ========================================== */

// Mock student database
const MOCK_STUDENTS = {
    'STU001': {
        id: 'STU001',
        password: 'pass123',
        name: 'Arjun Sharma',
        class: 'BSc CS - Year 3',
        section: 'A',
        rollNo: '2021CS042'
    },
    'STU002': {
        id: 'STU002',
        password: 'pass456',
        name: 'Priya Patel',
        class: 'BSc IT - Year 2',
        section: 'B',
        rollNo: '2022IT089'
    }
};

// Global state
let currentStudent = null;
let currentMonth = new Date().getMonth();
let currentYear = new Date().getFullYear();
let attendanceData = [];

/* ==========================================
   Initialization
   ========================================== */

document.addEventListener('DOMContentLoaded', () => {
    initializeLogin();
    initializeDashboard();
});

function initializeLogin() {
    const loginBtn = document.getElementById('loginBtn');
    const studentIdInput = document.getElementById('studentId');
    const passwordInput = document.getElementById('studentPassword');
    
    loginBtn.addEventListener('click', handleLogin);
    
    // Enable Enter key for login
    [studentIdInput, passwordInput].forEach(input => {
        input.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                handleLogin();
            }
        });
    });
}

function initializeDashboard() {
    const logoutBtn = document.getElementById('logoutBtn');
    const downloadBtn = document.getElementById('downloadBtn');
    const monthFilterSelect = document.getElementById('monthFilter');
    const prevMonthBtn = document.getElementById('prevMonth');
    const nextMonthBtn = document.getElementById('nextMonth');
    
    logoutBtn.addEventListener('click', handleLogout);
    downloadBtn.addEventListener('click', downloadRecords);
    monthFilterSelect.addEventListener('change', filterRecords);
    prevMonthBtn.addEventListener('click', () => changeMonth(-1));
    nextMonthBtn.addEventListener('click', () => changeMonth(1));
}

/* ==========================================
   Authentication
   ========================================== */

function handleLogin() {
    const studentId = document.getElementById('studentId').value.trim();
    const password = document.getElementById('studentPassword').value;
    const statusMsg = document.getElementById('loginStatus');
    
    // Clear previous status
    statusMsg.classList.remove('show', 'success', 'error');
    statusMsg.textContent = '';
    
    // Validate inputs
    if (!studentId || !password) {
        showStatus('Please enter both Student ID and Password', 'error');
        return;
    }
    
    // Check credentials
    const student = MOCK_STUDENTS[studentId];
    if (!student || student.password !== password) {
        showStatus('Invalid Student ID or Password', 'error');
        return;
    }
    
    // Successful login
    currentStudent = student;
    showLoading('Loading your dashboard...');
    
    // Generate attendance data
    setTimeout(() => {
        try {
            generateAttendanceData();
            switchScreen('dashboardScreen');
            loadDashboard();
        } catch (error) {
            console.error('Dashboard loading error:', error);
            showStatus('Error loading dashboard. Please try again.', 'error');
            switchScreen('loginScreen');
        } finally {
            hideLoading();
        }
    }, 1000);
}

function handleLogout() {
    currentStudent = null;
    attendanceData = [];
    document.getElementById('studentId').value = '';
    document.getElementById('studentPassword').value = '';
    switchScreen('loginScreen');
}

/* ==========================================
   Dashboard
   ========================================== */

function loadDashboard() {
    // Load student info
    document.getElementById('studentName').textContent = currentStudent.name;
    document.getElementById('studentIdDisplay').textContent = currentStudent.id;
    document.getElementById('studentClass').textContent = currentStudent.class;
    document.getElementById('studentSection').textContent = `Section ${currentStudent.section}`;
    
    // Calculate and display statistics
    const stats = calculateStatistics();
    displayStatistics(stats);
    
    // Render calendar
    renderCalendar();
    
    // Load recent activity
    loadRecentActivity();
    
    // Load records table
    loadRecordsTable();
}

function calculateStatistics() {
    const presentRecords = attendanceData.filter(r => r.status === 'Present');
    const absentRecords = attendanceData.filter(r => r.status === 'Absent');
    const totalDays = attendanceData.length;
    const presentDays = presentRecords.length;
    const absentDays = absentRecords.length;
    const attendancePercentage = totalDays > 0 ? Math.round((presentDays / totalDays) * 100) : 0;
    
    // Calculate streaks
    const streaks = calculateStreaks();
    
    // Get last check-in
    const lastCheckIn = presentRecords.length > 0 
        ? presentRecords[presentRecords.length - 1] 
        : null;
    
    return {
        totalDays,
        presentDays,
        absentDays,
        attendancePercentage,
        lastCheckIn: lastCheckIn ? formatDateTime(lastCheckIn.date, lastCheckIn.time) : 'No record',
        currentStreak: streaks.current,
        bestStreak: streaks.best
    };
}

function calculateStreaks() {
    let current = 0;
    let best = 0;
    let temp = 0;
    
    // Sort by date
    const sorted = [...attendanceData].sort((a, b) => new Date(a.date) - new Date(b.date));
    
    for (let i = 0; i < sorted.length; i++) {
        if (sorted[i].status === 'Present') {
            temp++;
            best = Math.max(best, temp);
        } else {
            temp = 0;
        }
    }
    
    // Calculate current streak from end
    for (let i = sorted.length - 1; i >= 0; i--) {
        if (sorted[i].status === 'Present') {
            current++;
        } else {
            break;
        }
    }
    
    return { current, best };
}

function displayStatistics(stats) {
    document.getElementById('attendancePercentage').textContent = `${stats.attendancePercentage}%`;
    document.getElementById('progressFill').style.width = `${stats.attendancePercentage}%`;
    document.getElementById('totalDays').textContent = stats.totalDays;
    document.getElementById('presentDays').textContent = stats.presentDays;
    document.getElementById('absentDays').textContent = stats.absentDays;
    document.getElementById('lastCheckin').textContent = stats.lastCheckIn;
    document.getElementById('currentStreak').textContent = `${stats.currentStreak} days`;
    document.getElementById('bestStreak').textContent = `${stats.bestStreak} days`;
}

/* ==========================================
   Calendar Rendering
   ========================================== */

function renderCalendar() {
    const monthNames = ['January', 'February', 'March', 'April', 'May', 'June', 
                       'July', 'August', 'September', 'October', 'November', 'December'];
    
    document.getElementById('currentMonth').textContent = `${monthNames[currentMonth]} ${currentYear}`;
    
    const calendarGrid = document.getElementById('calendarGrid');
    calendarGrid.innerHTML = '';
    
    // Add day headers
    const dayHeaders = ['Sun', 'Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
    dayHeaders.forEach(day => {
        const header = document.createElement('div');
        header.className = 'calendar-day header';
        header.textContent = day;
        calendarGrid.appendChild(header);
    });
    
    // Get first day of month and total days
    const firstDay = new Date(currentYear, currentMonth, 1).getDay();
    const daysInMonth = new Date(currentYear, currentMonth + 1, 0).getDate();
    const today = new Date();
    
    // Add empty cells for days before month starts
    for (let i = 0; i < firstDay; i++) {
        const emptyCell = document.createElement('div');
        emptyCell.className = 'calendar-day';
        calendarGrid.appendChild(emptyCell);
    }
    
    // Add days of month
    for (let day = 1; day <= daysInMonth; day++) {
        const dateStr = `${currentYear}-${String(currentMonth + 1).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
        const record = attendanceData.find(r => r.date === dateStr);
        
        const dayCell = document.createElement('div');
        dayCell.className = 'calendar-day';
        
        const currentDate = new Date(currentYear, currentMonth, day);
        const isToday = currentDate.toDateString() === today.toDateString();
        const isFuture = currentDate > today;
        
        if (isToday) {
            dayCell.classList.add('today');
        }
        
        if (isFuture) {
            dayCell.classList.add('future');
        } else if (record) {
            dayCell.classList.add(record.status.toLowerCase());
        } else {
            dayCell.classList.add('future');
        }
        
        dayCell.textContent = day;
        
        if (record) {
            dayCell.title = `${record.status} - ${record.time}`;
        }
        
        calendarGrid.appendChild(dayCell);
    }
}

function changeMonth(delta) {
    currentMonth += delta;
    
    if (currentMonth > 11) {
        currentMonth = 0;
        currentYear++;
    } else if (currentMonth < 0) {
        currentMonth = 11;
        currentYear--;
    }
    
    renderCalendar();
}

/* ==========================================
   Recent Activity
   ========================================== */

function loadRecentActivity() {
    const activityList = document.getElementById('activityList');
    activityList.innerHTML = '';
    
    // Get last 5 records
    const recentRecords = [...attendanceData]
        .sort((a, b) => new Date(b.date + ' ' + b.time) - new Date(a.date + ' ' + a.time))
        .slice(0, 5);
    
    if (recentRecords.length === 0) {
        activityList.innerHTML = '<p style="text-align: center; color: var(--text-muted); padding: 40px;">No activity yet</p>';
        return;
    }
    
    recentRecords.forEach(record => {
        const item = document.createElement('div');
        item.className = 'activity-item';
        
        const isPresent = record.status === 'Present';
        const icon = isPresent ? '✅' : '❌';
        const iconClass = isPresent ? 'success' : 'error';
        
        item.innerHTML = `
            <div class="activity-icon ${iconClass}">${icon}</div>
            <div class="activity-details">
                <div class="activity-title">${record.status}</div>
                <div class="activity-meta">
                    <span class="activity-time">⏰ ${formatDateTime(record.date, record.time)}</span>
                    <span>📋 ${record.verificationMethods.join(', ')}</span>
                </div>
            </div>
        `;
        
        activityList.appendChild(item);
    });
}

/* ==========================================
   Records Table
   ========================================== */

function loadRecordsTable(filteredData = null) {
    const tbody = document.getElementById('recordsTableBody');
    tbody.innerHTML = '';
    
    const dataToDisplay = filteredData || attendanceData;
    const sortedData = [...dataToDisplay].sort((a, b) => new Date(b.date + ' ' + b.time) - new Date(a.date + ' ' + a.time));
    
    if (sortedData.length === 0) {
        tbody.innerHTML = '<tr><td colspan="5" style="text-align: center; padding: 40px; color: var(--text-muted);">No records found</td></tr>';
        return;
    }
    
    sortedData.forEach((record, index) => {
        const row = document.createElement('tr');
        row.innerHTML = `
            <td class="monospace">${sortedData.length - index}</td>
            <td class="monospace">${formatDate(record.date)}</td>
            <td class="monospace">${record.time}</td>
            <td><span class="status-badge ${record.status.toLowerCase()}">${record.status}</span></td>
            <td>
                <div class="verification-badges">
                    ${record.verificationMethods.map(method => `<span class="verification-badge">${method}</span>`).join('')}
                </div>
            </td>
        `;
        tbody.appendChild(row);
    });
}

function filterRecords() {
    const monthFilter = document.getElementById('monthFilter').value;
    
    if (monthFilter === 'all') {
        loadRecordsTable();
        return;
    }
    
    const [year, month] = monthFilter.split('-');
    const filtered = attendanceData.filter(record => {
        const [recordYear, recordMonth] = record.date.split('-');
        return recordYear === year && recordMonth === month;
    });
    
    loadRecordsTable(filtered);
}

function downloadRecords() {
    if (attendanceData.length === 0) {
        showStatus('No records to download', 'error');
        return;
    }
    
    // Generate CSV
    let csv = 'Date,Time,Status,Verification Methods\n';
    attendanceData.forEach(record => {
        csv += `${record.date},${record.time},${record.status},"${record.verificationMethods.join(', ')}"\n`;
    });
    
    // Download
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `attendance_${currentStudent.id}_${new Date().toISOString().split('T')[0]}.csv`;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    window.URL.revokeObjectURL(url);
}

/* ==========================================
   Data Generation (Mock)
   ========================================== */

function generateAttendanceData() {
    attendanceData = [];
    const today = new Date();
    const startDate = new Date(today);
    startDate.setDate(startDate.getDate() - 60); // Last 60 days
    
    for (let d = new Date(startDate); d <= today; d.setDate(d.getDate() + 1)) {
        // Skip weekends
        if (d.getDay() === 0 || d.getDay() === 6) continue;
        
        const dateStr = `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
        
        // 85% attendance rate
        const isPresent = Math.random() > 0.15;
        
        if (isPresent) {
            const hour = 8 + Math.floor(Math.random() * 2); // 8-9 AM
            const minute = Math.floor(Math.random() * 60);
            const time = `${String(hour).padStart(2, '0')}:${String(minute).padStart(2, '0')}:${String(Math.floor(Math.random() * 60)).padStart(2, '0')}`;
            
            // Random verification methods
            const methods = ['QR Code', 'Face Recognition', 'Fingerprint'];
            const numMethods = 1 + Math.floor(Math.random() * methods.length);
            const selectedMethods = [];
            
            for (let i = 0; i < numMethods; i++) {
                const method = methods[Math.floor(Math.random() * methods.length)];
                if (!selectedMethods.includes(method)) {
                    selectedMethods.push(method);
                }
            }
            
            attendanceData.push({
                date: dateStr,
                time: time,
                status: 'Present',
                verificationMethods: selectedMethods.length > 0 ? selectedMethods : ['QR Code']
            });
        } else {
            attendanceData.push({
                date: dateStr,
                time: '--:--:--',
                status: 'Absent',
                verificationMethods: []
            });
        }
    }
    
    // Sort by date
    attendanceData.sort((a, b) => new Date(a.date) - new Date(b.date));
}

/* ==========================================
   Utility Functions
   ========================================== */

function switchScreen(screenId) {
    document.querySelectorAll('.screen').forEach(screen => {
        screen.classList.remove('active');
    });
    document.getElementById(screenId).classList.add('active');
}

function showLoading(message = 'Loading...') {
    const overlay = document.getElementById('loadingOverlay');
    const text = overlay.querySelector('p');
    text.textContent = message;
    overlay.classList.add('show');
}

function hideLoading() {
    document.getElementById('loadingOverlay').classList.remove('show');
}

function showStatus(message, type) {
    const statusMsg = document.getElementById('loginStatus');
    statusMsg.textContent = message;
    statusMsg.className = `status-message show ${type}`;
    
    setTimeout(() => {
        statusMsg.classList.remove('show');
    }, 4000);
}

function formatDate(dateStr) {
    const date = new Date(dateStr);
    const options = { day: '2-digit', month: 'short', year: 'numeric' };
    return date.toLocaleDateString('en-IN', options);
}

function formatDateTime(dateStr, timeStr) {
    const date = new Date(dateStr);
    const options = { day: '2-digit', month: 'short', year: 'numeric' };
    return `${date.toLocaleDateString('en-IN', options)} at ${timeStr}`;
}
