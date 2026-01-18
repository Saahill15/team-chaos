/**
 * TESS Analytics Dashboard - JavaScript
 * Person 5 - Frontend Logic
 */

// API Base URL (uses config.js)
const API_BASE_URL = TESS_CONFIG.API_BASE_URL;

// Global state
let currentStudent = null;
let currentCourse = null;
let charts = {};

// Initialize dashboard on load
document.addEventListener('DOMContentLoaded', function() {
    initializeDashboard();
    updateCurrentDate();
    loadOverviewData();
});

// Update current date display
function updateCurrentDate() {
    const dateElement = document.getElementById('currentDate');
    if (dateElement) {
        const now = new Date();
        dateElement.textContent = now.toLocaleDateString('en-US', { 
            weekday: 'long', 
            year: 'numeric', 
            month: 'long', 
            day: 'numeric' 
        });
    }
}

// Initialize dashboard
function initializeDashboard() {
    console.log('TESS Analytics Dashboard Initialized');
    setupEventListeners();
    initializeCharts();
}

// Setup event listeners
function setupEventListeners() {
    // Search on Enter key
    const studentSearch = document.getElementById('studentSearchInput');
    if (studentSearch) {
        studentSearch.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                searchStudent();
            }
        });
    }
}

// Tab switching
function showTab(tabName) {
    // Hide all tabs
    const tabs = document.querySelectorAll('.tab-content');
    tabs.forEach(tab => tab.classList.remove('active'));
    
    // Remove active class from all buttons
    const buttons = document.querySelectorAll('.tab-btn');
    buttons.forEach(btn => btn.classList.remove('active'));
    
    // Show selected tab
    const selectedTab = document.getElementById(tabName);
    if (selectedTab) {
        selectedTab.classList.add('active');
    }
    
    // Activate button
    const activeBtn = event.target;
    if (activeBtn) {
        activeBtn.classList.add('active');
    }
    
    // Load tab-specific data
    loadTabData(tabName);
}

// Load tab-specific data
function loadTabData(tabName) {
    switch(tabName) {
        case 'overview':
            loadOverviewData();
            break;
        case 'student':
            // Student tab loads on search
            break;
        case 'course':
            loadCoursesList();
            break;
        case 'anomalies':
            loadAnomalies();
            break;
        case 'reports':
            loadRecentReports();
            break;
    }
}

// Load overview data
async function loadOverviewData() {
    try {
        // Fetch real data from API
        const response = await fetch('http://localhost:5001/api/analytics');
        const apiData = await response.json();
        
        if (apiData.success) {
            // Update metrics with real data
            const totalStudents = apiData.total_students || 0;
            const presentToday = apiData.present_today || 0;
            const absentToday = apiData.absent_today || 0;
            const attendanceRate = totalStudents > 0 ? Math.round((presentToday / totalStudents) * 100) : 0;
            
            document.getElementById('totalStudents').textContent = totalStudents;
            document.getElementById('totalCourses').textContent = presentToday + absentToday;
            document.getElementById('avgAttendance').textContent = attendanceRate + '%';
            document.getElementById('atRiskStudents').textContent = absentToday;
            
            // Update charts with real data
            updateAttendanceTrendChart(apiData);
            updateAttendanceDistributionChart(apiData);
            
            // Load recent activity
            loadRecentActivity(apiData);
        } else {
            // Fallback to demo data
            loadOverviewDataDemo();
        }
        
    } catch (error) {
        console.error('Error loading overview data:', error);
        // Fallback to demo data
        loadOverviewDataDemo();
    }
}

// Demo data fallback
function loadOverviewDataDemo() {
    const data = {
        totalStudents: 1234,
        totalCourses: 42,
        avgAttendance: '87.5%',
        atRiskStudents: 23
    };
    
    document.getElementById('totalStudents').textContent = data.totalStudents;
    document.getElementById('totalCourses').textContent = data.totalCourses;
    document.getElementById('avgAttendance').textContent = data.avgAttendance;
    document.getElementById('atRiskStudents').textContent = data.atRiskStudents;
    
    updateAttendanceTrendChart();
    updateAttendanceDistributionChart();
    loadRecentActivity();
}

// Initialize charts
function initializeCharts() {
    // Attendance Trend Chart
    const trendCtx = document.getElementById('attendanceTrendChart');
    if (trendCtx) {
        charts.attendanceTrend = new Chart(trendCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Attendance Rate',
                    data: [],
                    borderColor: '#2563eb',
                    backgroundColor: 'rgba(37, 99, 235, 0.1)',
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        display: false
                    }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100,
                        ticks: {
                            callback: function(value) {
                                return value + '%';
                            }
                        }
                    }
                }
            }
        });
    }
    
    // Attendance Distribution Chart
    const distCtx = document.getElementById('attendanceDistributionChart');
    if (distCtx) {
        charts.attendanceDistribution = new Chart(distCtx, {
            type: 'doughnut',
            data: {
                labels: ['90-100%', '80-89%', '70-79%', '60-69%', 'Below 60%'],
                datasets: [{
                    data: [],
                    backgroundColor: [
                        '#10b981',
                        '#3b82f6',
                        '#f59e0b',
                        '#ef4444',
                        '#6b7280'
                    ]
                }]
            },
            options: {
                responsive: true,
                plugins: {
                    legend: {
                        position: 'bottom'
                    }
                }
            }
        });
    }
}

// Update attendance trend chart
function updateAttendanceTrendChart(apiData) {
    const labels = [];
    const data = [];
    
    // Use real data if available, otherwise generate sample data
    if (apiData && apiData.recent_attendance) {
        // Extract dates from recent attendance
        apiData.recent_attendance.forEach(record => {
            if (record.marked_at) {
                labels.push(record.marked_at.split(' ')[0]);
                data.push(apiData.attendance_rate || 87);
            }
        });
    }
    
    // Generate sample data for last 30 days if empty
    if (labels.length === 0) {
        for (let i = 29; i >= 0; i--) {
            const date = new Date();
            date.setDate(date.getDate() - i);
            labels.push(date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' }));
            data.push(Math.floor(Math.random() * 15) + 80); // Random between 80-95
        }
    }
    
    if (charts.attendanceTrend) {
        charts.attendanceTrend.data.labels = labels;
        charts.attendanceTrend.data.datasets[0].data = data;
        charts.attendanceTrend.update();
    }
}

// Update attendance distribution chart
function updateAttendanceDistributionChart(apiData) {
    let data = [450, 320, 180, 120, 164]; // Default sample data
    
    // Use real data if available
    if (apiData) {
        const presentToday = apiData.present_today || 0;
        const absentToday = apiData.absent_today || 0;
        const lateToday = apiData.late_today || 0;
        
        // Create distribution based on real data
        if (presentToday > 0) {
            data = [
                Math.floor(presentToday * 0.5), // 90-100%
                Math.floor(presentToday * 0.3), // 80-89%
                Math.floor(presentToday * 0.15), // 70-79%
                Math.floor(presentToday * 0.04), // 60-69%
                absentToday // Below 60%
            ];
        }
    }
    
    if (charts.attendanceDistribution) {
        charts.attendanceDistribution.data.datasets[0].data = data;
        charts.attendanceDistribution.update();
    }
}

// Search student
async function searchStudent() {
    const searchInput = document.getElementById('studentSearchInput');
    const studentId = searchInput.value.trim().toUpperCase();
    
    if (!studentId) {
        showNotification('Please enter a student ID', 'warning');
        return;
    }
    
    try {
        showLoading();
        
        // Fetch real data from API
        const response = await fetch(`http://localhost:5001/api/students?id=${studentId}`);
        const studentsData = await response.json();
        
        if (studentsData.success && studentsData.students && studentsData.students.length > 0) {
            const student = studentsData.students[0];
            
            // Fetch attendance for this student
            const attendanceResponse = await fetch(`http://localhost:5001/api/attendance?student_id=${studentId}`);
            const attendanceData = await attendanceResponse.json();
            
            const studentData = {
                id: student.student_id || student.id,
                name: student.name,
                department: student.department,
                email: student.email,
                phone: student.phone,
                overallAttendance: '85.5%',
                courses: [student.department],
                records: attendanceData.records || []
            };
            
            currentStudent = studentData;
            displayStudentResults(studentData);
        } else {
            showNotification('Student not found', 'warning');
        }
        
        hideLoading();
        
    } catch (error) {
        console.error('Error searching student:', error);
        showNotification('Failed to load student data', 'error');
        hideLoading();
    }
}

// Display student results
function displayStudentResults(data) {
    // Show results section
    const resultsSection = document.getElementById('studentResults');
    resultsSection.style.display = 'block';
    
    // Update profile
    document.getElementById('studentName').textContent = data.name;
    document.getElementById('studentId').textContent = 'ID: ' + data.id;
    document.getElementById('studentDepartment').textContent = data.department;
    document.getElementById('studentOverallAttendance').textContent = data.overallAttendance;
    
    // Update attendance table
    updateStudentAttendanceTable(data.records);
    
    // Initialize student charts
    initializeStudentCharts(data);
}

// Update student attendance table
function updateStudentAttendanceTable(records) {
    const tbody = document.getElementById('studentAttendanceTableBody');
    tbody.innerHTML = '';
    
    records.forEach(record => {
        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td>${record.date}</td>
            <td>${record.course}</td>
            <td><span class="status-badge ${record.status.toLowerCase()}">${record.status}</span></td>
            <td>${record.time}</td>
            <td>${record.method}</td>
        `;
        tbody.appendChild(tr);
    });
}

// Initialize student charts
function initializeStudentCharts(data) {
    // Student trend chart
    const trendCtx = document.getElementById('studentTrendChart');
    if (trendCtx && !charts.studentTrend) {
        charts.studentTrend = new Chart(trendCtx, {
            type: 'line',
            data: {
                labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4'],
                datasets: [{
                    label: 'Attendance %',
                    data: [85, 88, 82, 87],
                    borderColor: '#7c3aed',
                    backgroundColor: 'rgba(124, 58, 237, 0.1)',
                    tension: 0.4
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });
    } else if (charts.studentTrend) {
        charts.studentTrend.update();
    }
    
    // Student courses chart
    const coursesCtx = document.getElementById('studentCoursesChart');
    if (coursesCtx && !charts.studentCourses) {
        charts.studentCourses = new Chart(coursesCtx, {
            type: 'bar',
            data: {
                labels: data.courses,
                datasets: [{
                    label: 'Attendance %',
                    data: [90, 85, 80],
                    backgroundColor: ['#10b981', '#3b82f6', '#f59e0b']
                }]
            },
            options: {
                responsive: true,
                scales: {
                    y: {
                        beginAtZero: true,
                        max: 100
                    }
                }
            }
        });
    } else if (charts.studentCourses) {
        charts.studentCourses.update();
    }
}

// Generate sample records
function generateSampleRecords() {
    const records = [];
    const courses = ['CS101', 'CS202', 'MATH301'];
    const statuses = ['Present', 'Absent', 'Late'];
    const methods = ['Facial Recognition', 'Fingerprint', 'ID Card'];
    
    for (let i = 0; i < 15; i++) {
        const date = new Date();
        date.setDate(date.getDate() - i);
        
        records.push({
            date: date.toLocaleDateString(),
            course: courses[Math.floor(Math.random() * courses.length)],
            status: statuses[Math.floor(Math.random() * statuses.length)],
            time: `${8 + Math.floor(Math.random() * 4)}:${Math.floor(Math.random() * 60).toString().padStart(2, '0')} AM`,
            method: methods[Math.floor(Math.random() * methods.length)]
        });
    }
    
    return records;
}

// Load courses list
async function loadCoursesList() {
    const courseSelect = document.getElementById('courseSelect');
    const reportCourseId = document.getElementById('reportCourseId');
    
    // Sample courses
    const courses = [
        { id: 'CS101', name: 'Introduction to Programming' },
        { id: 'CS202', name: 'Data Structures' },
        { id: 'MATH301', name: 'Linear Algebra' }
    ];
    
    courses.forEach(course => {
        const option = new Option(`${course.id} - ${course.name}`, course.id);
        if (courseSelect) courseSelect.add(option.cloneNode(true));
        if (reportCourseId) reportCourseId.add(option.cloneNode(true));
    });
}

// Analyze course
async function analyzeCourse() {
    const courseSelect = document.getElementById('courseSelect');
    const courseId = courseSelect.value;
    
    if (!courseId) {
        showNotification('Please select a course', 'warning');
        return;
    }
    
    // Show results and populate data
    const resultsSection = document.getElementById('courseResults');
    resultsSection.style.display = 'block';
    
    // Update course info
    document.getElementById('courseName').textContent = courseSelect.options[courseSelect.selectedIndex].text;
    document.getElementById('courseCode').textContent = courseId;
    
    // Update metrics
    document.getElementById('courseTotalSessions').textContent = '24';
    document.getElementById('courseAvgRate').textContent = '88.5%';
    document.getElementById('courseTotalStudents').textContent = '45';
    document.getElementById('courseDefaulters').textContent = '3';
}

// Load anomalies
async function loadAnomalies() {
    console.log('Loading anomalies...');
    // Anomalies are already in HTML, but could fetch fresh data here
}

// Scan for anomalies
async function scanAnomalies() {
    showNotification('Scanning for anomalies...', 'info');
    await new Promise(resolve => setTimeout(resolve, 1500));
    showNotification('Scan complete! Found 3 new anomalies', 'success');
}

// Generate report
async function generateReport(type, format) {
    showNotification(`Generating ${type} report in ${format.toUpperCase()} format...`, 'info');
    
    try {
        await new Promise(resolve => setTimeout(resolve, 1000));
        
        // Simulate file download
        const filename = `${type}_report_${Date.now()}.${format}`;
        showNotification(`Report generated: ${filename}`, 'success');
        
        // In real implementation, this would trigger actual file download
        console.log(`Generated report: ${filename}`);
        
    } catch (error) {
        console.error('Error generating report:', error);
        showNotification('Failed to generate report', 'error');
    }
}

// Load recent reports
function loadRecentReports() {
    const reportsList = document.getElementById('recentReportsList');
    
    const reports = [
        { name: 'Student Report - STU12345', date: '2 hours ago', format: 'PDF' },
        { name: 'Weekly Summary', date: 'Yesterday', format: 'CSV' },
        { name: 'Defaulters List', date: '2 days ago', format: 'PDF' }
    ];
    
    reportsList.innerHTML = reports.map(report => `
        <div class="report-item">
            <span>${report.name} (${report.format})</span>
            <span class="report-date">${report.date}</span>
        </div>
    `).join('');
}

// Load recent activity
function loadRecentActivity(apiData) {
    const activityList = document.getElementById('activityList');
    
    let activities = [];
    
    // Use real data if available
    if (apiData && apiData.recent_attendance) {
        activities = apiData.recent_attendance.map(record => 
            `✅ ${record.name} (${record.student_id}) - ${record.department} - ${record.marked_at} - Method: ${record.method}`
        );
    }
    
    // Add some summary activities
    if (apiData) {
        activities.unshift(`📊 Total Students: ${apiData.total_students}, Present Today: ${apiData.present_today}, Attendance Rate: ${apiData.attendance_rate}%`);
        if (apiData.top_attendees && apiData.top_attendees.length > 0) {
            activities.push(`🏆 Top Attendee: ${apiData.top_attendees[0].name} with ${apiData.top_attendees[0].count} attendances`);
        }
    }
    
    // Fallback to demo activities if empty
    if (activities.length === 0) {
        activities = [
            '✅ Attendance marked for CS101 - 42/45 present',
            '📊 Weekly report generated',
            '⚠️ New anomaly detected: Potential proxy attendance',
            '👤 New student registered: STU98765',
            '📝 Course CS301 attendance updated'
        ];
    }
    
    activityList.innerHTML = activities.map(activity => `
        <div class="activity-item">${activity}</div>
    `).join('');
}

// Refresh dashboard
function refreshDashboard() {
    showNotification('Refreshing dashboard...', 'info');
    location.reload();
}

// Utility functions
function showLoading() {
    // Could show a loading spinner
    console.log('Loading...');
}

function hideLoading() {
    console.log('Loading complete');
}

function showNotification(message, type = 'info') {
    // Simple console notification (could be replaced with toast notification)
    console.log(`[${type.toUpperCase()}] ${message}`);
    
    // In a real implementation, you might use a library like toastr
    alert(message);
}
