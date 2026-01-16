/**
 * Faculty Dashboard JavaScript
 * Handles faculty portal functionality
 * Person 4 - Frontend UI
 */

// Initialize dashboard on load
window.addEventListener('load', function() {
    showOverview();
    loadDashboardData();
});

/**
 * Load dashboard data from backend
 */
async function loadDashboardData() {
    try {
        // Get all students
        const studentsResult = await apiClient.getAllStudents();
        
        if (studentsResult.success) {
            updateStatistics(studentsResult.students);
        }
        
        // Get statistics
        const statsResult = await apiClient.getStatistics();
        if (statsResult.success) {
            updateRecentActivity(statsResult.statistics);
        }
    } catch (error) {
        console.error('Error loading dashboard data:', error);
        loadMockData();
    }
}

/**
 * Update statistics cards
 */
function updateStatistics(students) {
    document.getElementById('totalStudents').textContent = students.length;
    
    // Mock data for demonstration
    document.getElementById('todayPresent').textContent = Math.floor(students.length * 0.85);
    document.getElementById('anomaliesDetected').textContent = '3';
    document.getElementById('attendanceRate').textContent = '85%';
}

/**
 * Load mock data for demonstration
 */
function loadMockData() {
    document.getElementById('totalStudents').textContent = '20';
    document.getElementById('todayPresent').textContent = '17';
    document.getElementById('anomaliesDetected').textContent = '3';
    document.getElementById('attendanceRate').textContent = '85%';
    
    // Load mock recent activity
    const mockActivity = `
        <tr>
            <td>09:45 AM</td>
            <td>A101</td>
            <td>Raj Kumar</td>
            <td><span class="badge badge-success">Verified</span></td>
            <td>0</td>
            <td><button class="btn btn-small btn-secondary" onclick="viewDetails('A101')">View</button></td>
        </tr>
        <tr>
            <td>09:42 AM</td>
            <td>A102</td>
            <td>Priya Sharma</td>
            <td><span class="badge badge-success">Verified</span></td>
            <td>0</td>
            <td><button class="btn btn-small btn-secondary" onclick="viewDetails('A102')">View</button></td>
        </tr>
        <tr>
            <td>09:40 AM</td>
            <td>A103</td>
            <td>Arjun Patel</td>
            <td><span class="badge badge-danger">Failed</span></td>
            <td>70</td>
            <td><button class="btn btn-small btn-secondary" onclick="viewDetails('A103')">View</button></td>
        </tr>
        <tr>
            <td>09:38 AM</td>
            <td>A104</td>
            <td>Sneha Gupta</td>
            <td><span class="badge badge-success">Verified</span></td>
            <td>0</td>
            <td><button class="btn btn-small btn-secondary" onclick="viewDetails('A104')">View</button></td>
        </tr>
        <tr>
            <td>09:35 AM</td>
            <td>A105</td>
            <td>Vikram Singh</td>
            <td><span class="badge badge-success">Verified</span></td>
            <td>0</td>
            <td><button class="btn btn-small btn-secondary" onclick="viewDetails('A105')">View</button></td>
        </tr>
    `;
    document.getElementById('recentActivityTable').innerHTML = mockActivity;
}

/**
 * Update recent activity table
 */
function updateRecentActivity(statistics) {
    const tableBody = document.getElementById('recentActivityTable');
    
    if (!statistics || !statistics.total_verifications) {
        tableBody.innerHTML = '<tr><td colspan="6" class="loading-cell">No recent activity</td></tr>';
        return;
    }
    
    // This will be populated with actual data from Person 2's database
    loadMockData();
}

/**
 * View student details
 */
function viewDetails(studentId) {
    alert(`Viewing details for ${studentId}\n\nThis will open a detailed modal with:\n- Full verification history\n- Risk score analysis\n- Authentication factors\n- Anomaly reports\n\nIntegration: Person 2 (Database) + Person 5 (Analytics)`);
}

/**
 * Show overview section
 */
function showOverview() {
    hideAllSections();
    document.getElementById('overviewSection').style.display = 'block';
    updateActiveNav(0);
}

/**
 * Show student list section
 */
async function showStudentList() {
    hideAllSections();
    document.getElementById('studentsSection').style.display = 'block';
    updateActiveNav(1);
    
    try {
        const result = await apiClient.getAllStudents();
        
        if (result.success) {
            displayStudents(result.students);
        }
    } catch (error) {
        console.error('Error loading students:', error);
        displayMockStudents();
    }
}

/**
 * Display students grid
 */
function displayStudents(students) {
    const gridEl = document.getElementById('studentsGrid');
    
    let html = '';
    students.forEach(student => {
        const statusClass = student.status === 'active' ? 'badge-success' : 'badge-danger';
        html += `
            <div class="student-card">
                <img src="https://via.placeholder.com/100" alt="${student.name}" style="width: 100px; height: 100px; border-radius: 50%; margin-bottom: 15px;">
                <h4>${student.name}</h4>
                <p style="color: var(--text-secondary); margin: 10px 0;">${student.student_id}</p>
                <p style="color: var(--text-secondary); margin-bottom: 15px;">${student.department}</p>
                <span class="badge ${statusClass}">${student.status}</span>
                <button class="btn btn-primary btn-small" style="margin-top: 15px; width: 100%;" onclick="viewDetails('${student.student_id}')">
                    View Profile
                </button>
            </div>
        `;
    });
    
    gridEl.innerHTML = html;
}

/**
 * Display mock students
 */
function displayMockStudents() {
    const mockStudents = [
        { student_id: 'A101', name: 'Raj Kumar', department: 'Computer Science', status: 'active' },
        { student_id: 'A102', name: 'Priya Sharma', department: 'Information Technology', status: 'active' },
        { student_id: 'A103', name: 'Arjun Patel', department: 'Computer Science', status: 'active' },
        { student_id: 'A104', name: 'Sneha Gupta', department: 'Electronics', status: 'active' },
        { student_id: 'A105', name: 'Vikram Singh', department: 'Computer Science', status: 'active' },
        { student_id: 'A108', name: 'Amit Verma', department: 'Computer Science', status: 'suspended' }
    ];
    
    displayStudents(mockStudents);
}

/**
 * Search students
 */
function searchStudents() {
    const searchTerm = document.getElementById('studentSearch').value.toLowerCase();
    alert(`Searching for: ${searchTerm}\n\nThis will filter students by:\n- Name\n- Student ID\n- Department\n\nIntegration with Person 2's database API`);
}

/**
 * Show analytics section
 */
function showAnalytics() {
    hideAllSections();
    document.getElementById('analyticsSection').style.display = 'block';
    updateActiveNav(2);
    
    // This section will be integrated with Person 5's analytics engine
    setTimeout(() => {
        const message = `
            📊 Analytics Integration Point
            
            This section will display:
            ✓ Attendance trend charts
            ✓ Anomaly detection patterns
            ✓ Risk score distributions
            ✓ Time-series analysis
            ✓ Predictive insights
            
            Powered by Person 5's Analytics Engine
            Using data from Person 2's MySQL database
        `;
        console.log(message);
    }, 500);
}

/**
 * Show reports section
 */
function showReports() {
    hideAllSections();
    document.getElementById('reportsSection').style.display = 'block';
    updateActiveNav(3);
}

/**
 * Generate report
 */
function generateReport() {
    alert('Report generation feature\n\nThis will:\n- Query Person 2\'s database\n- Apply Person 5\'s analytics\n- Generate comprehensive PDF/Excel reports\n\nComing soon!');
}

/**
 * Generate custom report
 */
function generateCustomReport() {
    const reportType = document.getElementById('reportType').value;
    const fromDate = document.getElementById('fromDate').value;
    const toDate = document.getElementById('toDate').value;
    
    const previewEl = document.getElementById('reportPreview');
    previewEl.innerHTML = `
        <h3>📄 ${reportType.charAt(0).toUpperCase() + reportType.slice(1)} Report</h3>
        <div class="report-content">
            <div style="background: var(--light-gray); padding: 20px; border-radius: 10px; margin: 20px 0;">
                <h4>Report Configuration</h4>
                <p><strong>Type:</strong> ${reportType}</p>
                <p><strong>From:</strong> ${fromDate || 'Not specified'}</p>
                <p><strong>To:</strong> ${toDate || 'Not specified'}</p>
            </div>
            
            <div style="margin: 20px 0;">
                <h4>Summary Statistics</h4>
                <ul style="line-height: 2;">
                    <li>Total Students: 20</li>
                    <li>Total Attendance Records: 340</li>
                    <li>Average Attendance Rate: 85%</li>
                    <li>Anomalies Detected: 12</li>
                    <li>Failed Verifications: 8</li>
                </ul>
            </div>
            
            <div style="background: #fef3c7; padding: 15px; border-radius: 8px; border-left: 4px solid var(--warning-color);">
                <p><strong>⚠️ Integration Note:</strong></p>
                <p>Detailed report generation requires:</p>
                <ul>
                    <li>✓ Person 2: MySQL database query APIs</li>
                    <li>✓ Person 5: Analytics processing engine</li>
                    <li>✓ PDF/Excel export libraries</li>
                </ul>
            </div>
        </div>
    `;
}

/**
 * Export functions
 */
function exportPDF() {
    alert('Export as PDF\n\nThis will generate a formatted PDF report using a library like jsPDF or backend PDF generation.');
}

function exportExcel() {
    alert('Export as Excel\n\nThis will generate an Excel file using libraries like SheetJS or backend Excel generation.');
}

function exportCSV() {
    alert('Export as CSV\n\nThis will generate a CSV file with all report data for easy import into other tools.');
}

/**
 * Refresh dashboard data
 */
async function refreshData() {
    document.getElementById('totalStudents').textContent = '-';
    document.getElementById('todayPresent').textContent = '-';
    document.getElementById('anomaliesDetected').textContent = '-';
    document.getElementById('attendanceRate').textContent = '-';
    
    await loadDashboardData();
}

/**
 * Export data
 */
function exportData() {
    alert('Export All Data\n\nThis will export:\n- Student roster\n- Attendance records\n- Anomaly reports\n- Statistics\n\nFormat: Excel, CSV, or PDF');
}

/**
 * Helper functions
 */
function hideAllSections() {
    document.getElementById('overviewSection').style.display = 'none';
    document.getElementById('studentsSection').style.display = 'none';
    document.getElementById('analyticsSection').style.display = 'none';
    document.getElementById('reportsSection').style.display = 'none';
}

function updateActiveNav(index) {
    const navLinks = document.querySelectorAll('.nav-link');
    navLinks.forEach((link, i) => {
        if (i === index + 1) { // +1 because Home is index 0
            link.classList.add('active');
        } else {
            link.classList.remove('active');
        }
    });
}
