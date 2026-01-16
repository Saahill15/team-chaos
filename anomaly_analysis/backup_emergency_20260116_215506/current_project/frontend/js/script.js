/**
 * TESS - Main Dashboard JavaScript (Person 4)
 * Enhanced with Creative Animations and Interactions
 */

// Configuration (uses config.js)
const API_BASE_URL = TESS_CONFIG.API_BASE_URL;
const CURRENT_STUDENT_ID = TESS_CONFIG.DEFAULT_STUDENT_ID;

// State
let selectedVerificationMethod = null;

/**
 * Initialize dashboard when page loads
 */
document.addEventListener('DOMContentLoaded', function() {
    console.log('🚀 TESS Dashboard Initializing...');
    
    // Add particles effect
    createParticles();
    
    // Add hover effects to stat cards
    initializeStatCardAnimations();
    
    // Load dashboard data
    loadDashboardStats();
    loadRecentAlerts();
    loadAttendanceRecords();
    
    // Set up auto-refresh every 30 seconds
    setInterval(refreshDashboard, 30000);
    
    // Add typing effect to page header
    typeWriterEffect();
    
    console.log('✅ Dashboard Ready!');
});

/**
 * Load dashboard statistics from Analytics API with animations
 */
async function loadDashboardStats() {
    try {
        // Fetch analytics overview
        const response = await fetch(`${API_BASE_URL}/analytics/overview`);
        const data = await response.json();
        
        if (data.success) {
            // Update today's attendance with counter animation
            animateCounter(document.getElementById('todayAttendance'), 0, data.data.today_attendance, '%', 1000);
            
            // Update active courses
            animateCounter(document.getElementById('activeCourses'), 0, data.data.total_courses || 7, '', 800);
            
            // Fetch student-specific data
            await loadStudentStats();
        }
    } catch (error) {
        console.error('❌ Error loading dashboard stats:', error);
        showErrorInStats();
    }
}

/**
 * Animate number counter
 */
function animateCounter(element, start, end, suffix = '', duration = 1000) {
    let startTime = null;
    
    function animation(currentTime) {
        if (!startTime) startTime = currentTime;
        const progress = Math.min((currentTime - startTime) / duration, 1);
        const value = Math.floor(progress * (end - start) + start);
        element.textContent = value + suffix;
        
        if (progress < 1) {
            requestAnimationFrame(animation);
        }
    }
    
    requestAnimationFrame(animation);
}

/**
 * Load student-specific statistics with animations
 */
async function loadStudentStats() {
    try {
        const response = await fetch(`${API_BASE_URL}/analytics/student/${CURRENT_STUDENT_ID}`);
        const data = await response.json();
        
        if (data.success) {
            const stats = data.data;
            
            // Update your attendance with animation
            const percentage = stats.attendance_percentage || 0;
            animateCounter(document.getElementById('yourAttendance'), 0, percentage, '%', 1200);
            
            // Update status message with fade-in effect
            const statusEl = document.getElementById('yourAttendanceStatus');
            statusEl.style.opacity = '0';
            setTimeout(() => {
                if (percentage >= 75) {
                    statusEl.textContent = '✅ Good standing';
                    statusEl.style.color = 'var(--success-color)';
                } else {
                    statusEl.textContent = '⚠️ Below threshold';
                    statusEl.style.color = 'var(--warning-color)';
                }
                statusEl.style.transition = 'opacity 0.5s';
                statusEl.style.opacity = '1';
            }, 500);
        }
    } catch (error) {
        console.error('❌ Error loading student stats:', error);
        document.getElementById('yourAttendance').textContent = '-';
        document.getElementById('yourAttendanceStatus').textContent = 'Data unavailable';
    }
}

/**
 * Load recent alerts from Analytics API
 */
async function loadRecentAlerts() {
    try {
        const response = await fetch(`${API_BASE_URL}/analytics/anomalies?limit=5`);
        const data = await response.json();
        
        const alertsList = document.getElementById('alertsList');
        
        if (data.success && data.data.anomalies.length > 0) {
            const alerts = data.data.anomalies;
            
            // Update alert count
            document.getElementById('alertCount').textContent = alerts.length;
            document.getElementById('alertStatus').textContent = 
                alerts.some(a => a.severity === 'critical') ? 'Needs attention' : 'All clear';
            
            // Display alerts
            alertsList.innerHTML = alerts.slice(0, 5).map(alert => {
                const severityClass = alert.severity === 'critical' ? 'alert-critical' : 
                                     alert.severity === 'high' ? 'alert-warning' : 'alert-info';
                return `
                    <div class="alert-item ${severityClass}">
                        <strong>${getSeverityEmoji(alert.severity)} ${alert.type}</strong><br>
                        <small>${alert.description}</small><br>
                        <small style="color: var(--text-secondary);">
                            ${formatDate(alert.detected_at)}
                        </small>
                    </div>
                `;
            }).join('');
        } else {
            // No alerts
            document.getElementById('alertCount').textContent = '0';
            document.getElementById('alertStatus').textContent = 'All clear ✅';
            alertsList.innerHTML = `
                <div class="alert-item alert-info">
                    ✅ No alerts at this time. Your attendance is looking good!
                </div>
            `;
        }
    } catch (error) {
        console.error('❌ Error loading alerts:', error);
        document.getElementById('alertCount').textContent = '-';
        document.getElementById('alertStatus').textContent = 'Error loading';
        document.getElementById('alertsList').innerHTML = `
            <div class="alert-item">
                ⚠️ Unable to load alerts. Please try again later.
            </div>
        `;
    }
}

/**
 * Load recent attendance records
 */
async function loadAttendanceRecords() {
    try {
        const response = await fetch(`${API_BASE_URL}/analytics/student/${CURRENT_STUDENT_ID}/records?limit=10`);
        const data = await response.json();
        
        const tableBody = document.getElementById('attendanceTableBody');
        
        if (data.success && data.data.records && data.data.records.length > 0) {
            const records = data.data.records;
            
            tableBody.innerHTML = records.map(record => `
                <tr>
                    <td>${formatDate(record.timestamp)}</td>
                    <td><strong>${record.course_id}</strong></td>
                    <td>${formatTime(record.timestamp)}</td>
                    <td><span class="status-badge status-${record.status.toLowerCase()}">${record.status}</span></td>
                    <td>${record.verification_method || 'Face'}</td>
                    <td>${(record.confidence_score * 100).toFixed(1)}%</td>
                </tr>
            `).join('');
        } else {
            // Show sample data if no real data available
            tableBody.innerHTML = `
                <tr>
                    <td colspan="6" class="text-center" style="padding: 2rem; color: var(--text-secondary);">
                        📋 No attendance records found. Mark your attendance to see records here.
                    </td>
                </tr>
            `;
        }
    } catch (error) {
        console.error('❌ Error loading attendance records:', error);
        document.getElementById('attendanceTableBody').innerHTML = `
            <tr>
                <td colspan="6" class="text-center" style="color: var(--danger-color);">
                    ⚠️ Error loading records. Please refresh the page.
                </td>
            </tr>
        `;
    }
}

/**
 * Select verification method
 */
function selectVerification(method) {
    selectedVerificationMethod = method;
    
    // Update UI
    document.querySelectorAll('.verification-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.closest('.verification-btn').classList.add('active');
    
    // Show verification area
    const verificationArea = document.getElementById('verificationArea');
    verificationArea.style.display = 'block';
    
    // Update verification preview based on method
    const preview = verificationArea.querySelector('.verification-preview');
    switch(method) {
        case 'face':
            preview.innerHTML = `
                <div style="text-align: center;">
                    <p style="font-size: 4rem; margin-bottom: 1rem;">📷</p>
                    <p><strong>Face Recognition Selected</strong></p>
                    <p style="color: var(--text-secondary); font-size: 0.9rem;">
                        Position your face in front of the camera
                    </p>
                    <button class="btn btn-primary" style="margin-top: 1rem;" onclick="startFaceCapture()">
                        Start Camera
                    </button>
                </div>
            `;
            break;
        case 'fingerprint':
            preview.innerHTML = `
                <div style="text-align: center;">
                    <p style="font-size: 4rem; margin-bottom: 1rem;">👆</p>
                    <p><strong>Fingerprint Scanner Selected</strong></p>
                    <p style="color: var(--text-secondary); font-size: 0.9rem;">
                        Place your finger on the scanner
                    </p>
                </div>
            `;
            break;
        case 'idcard':
            preview.innerHTML = `
                <div style="text-align: center;">
                    <p style="font-size: 4rem; margin-bottom: 1rem;">🪪</p>
                    <p><strong>ID Card Scanner Selected</strong></p>
                    <p style="color: var(--text-secondary); font-size: 0.9rem;">
                        Scan your student ID card
                    </p>
                </div>
            `;
            break;
    }
}

/**
 * Start face capture (Person 1 integration point)
 */
function startFaceCapture() {
    alert('📷 Face recognition module will be integrated here by Person 1 (Sahil)');
    // TODO: Integrate with Person 1's facial recognition module
}

/**
 * Submit attendance
 */
async function submitAttendance() {
    const courseId = document.getElementById('courseSelect').value;
    
    if (!courseId) {
        alert('⚠️ Please select a course');
        return;
    }
    
    if (!selectedVerificationMethod) {
        alert('⚠️ Please select a verification method');
        return;
    }
    
    // Show loading
    const btn = event.target;
    const originalText = btn.innerHTML;
    btn.innerHTML = '<span class="loading-spinner">⏳</span> Submitting...';
    btn.disabled = true;
    
    try {
        // TODO: Replace with actual API call to Person 2's backend
        await new Promise(resolve => setTimeout(resolve, 1500)); // Simulate API call
        
        alert('✅ Attendance marked successfully!');
        
        // Refresh records
        await loadAttendanceRecords();
        await loadDashboardStats();
        
        // Reset form
        document.getElementById('courseSelect').value = '';
        selectedVerificationMethod = null;
        document.querySelectorAll('.verification-btn').forEach(btn => {
            btn.classList.remove('active');
        });
        document.getElementById('verificationArea').style.display = 'none';
        
    } catch (error) {
        console.error('❌ Error submitting attendance:', error);
        alert('❌ Failed to mark attendance. Please try again.');
    } finally {
        btn.innerHTML = originalText;
        btn.disabled = false;
    }
}

/**
 * Refresh dashboard data
 */
async function refreshDashboard() {
    console.log('🔄 Refreshing dashboard...');
    await loadDashboardStats();
    await loadRecentAlerts();
}

/**
 * Refresh records manually
 */
async function refreshRecords() {
    const btn = event.target;
    const originalText = btn.innerHTML;
    btn.innerHTML = '<span class="loading-spinner">⏳</span> Refreshing...';
    btn.disabled = true;
    
    try {
        await loadAttendanceRecords();
    } finally {
        setTimeout(() => {
            btn.innerHTML = originalText;
            btn.disabled = false;
        }, 500);
    }
}

/**
 * Open attendance modal
 */
function openAttendanceModal() {
    document.getElementById('attendanceModal').classList.add('active');
}

/**
 * Close attendance modal
 */
function closeAttendanceModal() {
    document.getElementById('attendanceModal').classList.remove('active');
}

/**
 * Show error in stats cards
 */
function showErrorInStats() {
    document.getElementById('todayAttendance').innerHTML = 
        '<span style="font-size: 1rem;">Error</span>';
    document.getElementById('yourAttendance').innerHTML = 
        '<span style="font-size: 1rem;">Error</span>';
    document.getElementById('activeCourses').innerHTML = 
        '<span style="font-size: 1rem;">Error</span>';
}

/**
 * Utility Functions
 */

function getSeverityEmoji(severity) {
    const emojis = {
        'critical': '🚨',
        'high': '⚠️',
        'medium': 'ℹ️',
        'low': '💡'
    };
    return emojis[severity] || 'ℹ️';
}

function formatDate(dateString) {
    const date = new Date(dateString);
    const today = new Date();
    const yesterday = new Date(today);
    yesterday.setDate(yesterday.getDate() - 1);
    
    if (date.toDateString() === today.toDateString()) {
        return 'Today';
    } else if (date.toDateString() === yesterday.toDateString()) {
        return 'Yesterday';
    } else {
        return date.toLocaleDateString('en-US', { 
            month: 'short', 
            day: 'numeric',
            year: date.getFullYear() !== today.getFullYear() ? 'numeric' : undefined
        });
    }
}

function formatTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleTimeString('en-US', { 
        hour: '2-digit', 
        minute: '2-digit'
    });
}

// Close modal when clicking outside
document.addEventListener('click', function(event) {
    const modal = document.getElementById('attendanceModal');
    if (event.target === modal) {
        closeAttendanceModal();
    }
});

/**
 * Creative UI Enhancement Functions
 */

/**
 * Create floating particles effect
 */
function createParticles() {
    const particlesContainer = document.createElement('div');
    particlesContainer.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        z-index: 0;
    `;
    document.body.appendChild(particlesContainer);
    
    for (let i = 0; i < 20; i++) {
        const particle = document.createElement('div');
        particle.style.cssText = `
            position: absolute;
            width: ${Math.random() * 4 + 2}px;
            height: ${Math.random() * 4 + 2}px;
            background: rgba(255, 255, 255, 0.5);
            border-radius: 50%;
            left: ${Math.random() * 100}%;
            top: ${Math.random() * 100}%;
            animation: particleFloat ${Math.random() * 10 + 10}s ease-in-out infinite;
            animation-delay: ${Math.random() * 5}s;
        `;
        particlesContainer.appendChild(particle);
    }
    
    // Add CSS animation
    const style = document.createElement('style');
    style.textContent = `
        @keyframes particleFloat {
            0%, 100% { transform: translateY(0) translateX(0); opacity: 0; }
            10% { opacity: 1; }
            90% { opacity: 1; }
            100% { transform: translateY(-100vh) translateX(${Math.random() * 100 - 50}px); opacity: 0; }
        }
    `;
    document.head.appendChild(style);
}

/**
 * Initialize stat card animations
 */
function initializeStatCardAnimations() {
    const statCards = document.querySelectorAll('.stat-card');
    statCards.forEach((card, index) => {
        card.style.animation = `fadeIn 0.6s ease-out ${index * 0.1}s backwards`;
        
        // Add tilt effect on mouse move
        card.addEventListener('mousemove', (e) => {
            const rect = card.getBoundingClientRect();
            const x = e.clientX - rect.left;
            const y = e.clientY - rect.top;
            
            const centerX = rect.width / 2;
            const centerY = rect.height / 2;
            
            const rotateX = (y - centerY) / 10;
            const rotateY = (centerX - x) / 10;
            
            card.style.transform = `perspective(1000px) rotateX(${rotateX}deg) rotateY(${rotateY}deg) translateY(-8px) scale(1.02)`;
        });
        
        card.addEventListener('mouseleave', () => {
            card.style.transform = '';
        });
    });
}

/**
 * Typing effect for page header
 */
function typeWriterEffect() {
    const heading = document.querySelector('.page-header h2');
    if (!heading) return;
    
    const text = heading.textContent;
    heading.textContent = '';
    heading.style.borderRight = '2px solid';
    heading.style.paddingRight = '5px';
    
    let i = 0;
    const typeSpeed = 100;
    
    function type() {
        if (i < text.length) {
            heading.textContent += text.charAt(i);
            i++;
            setTimeout(type, typeSpeed);
        } else {
            heading.style.borderRight = 'none';
        }
    }
    
    setTimeout(type, 500);
}

/**
 * Add ripple effect to buttons
 */
document.addEventListener('click', function(e) {
    if (e.target.classList.contains('btn') || e.target.closest('.btn')) {
        const button = e.target.classList.contains('btn') ? e.target : e.target.closest('.btn');
        
        const ripple = document.createElement('span');
        const rect = button.getBoundingClientRect();
        const size = Math.max(rect.width, rect.height);
        const x = e.clientX - rect.left - size / 2;
        const y = e.clientY - rect.top - size / 2;
        
        ripple.style.cssText = `
            position: absolute;
            width: ${size}px;
            height: ${size}px;
            border-radius: 50%;
            background: rgba(255, 255, 255, 0.6);
            top: ${y}px;
            left: ${x}px;
            transform: scale(0);
            animation: ripple 0.6s ease-out;
            pointer-events: none;
        `;
        
        const oldRipple = button.querySelector('span');
        if (oldRipple) {
            oldRipple.remove();
        }
        
        button.style.position = 'relative';
        button.style.overflow = 'hidden';
        button.appendChild(ripple);
        
        setTimeout(() => ripple.remove(), 600);
    }
});

// Add ripple animation
const rippleStyle = document.createElement('style');
rippleStyle.textContent = `
    @keyframes ripple {
        to {
            transform: scale(4);
            opacity: 0;
        }
    }
`;
document.head.appendChild(rippleStyle);
