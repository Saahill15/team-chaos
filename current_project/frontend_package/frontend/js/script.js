/**
 * Main JavaScript file for landing page
 * Person 4 - Frontend UI
 */

// Add smooth scroll behavior
document.addEventListener('DOMContentLoaded', function() {
    // Add animations on scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.style.animation = 'fadeInUp 0.6s ease-out';
            }
        });
    }, observerOptions);

    // Observe feature cards
    document.querySelectorAll('.feature-card, .role-card').forEach(card => {
        observer.observe(card);
    });
});

// Add fadeInUp animation
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeInUp {
        from {
            opacity: 0;
            transform: translateY(30px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
`;
document.head.appendChild(style);

// Navigation helpers
function navigateToStudentPortal() {
    window.location.href = 'student-dashboard.html';
}

function navigateToFacultyPortal() {
    window.location.href = 'faculty-dashboard.html';
}

// API health check on page load
window.addEventListener('load', async function() {
    try {
        if (typeof apiClient !== 'undefined') {
            const health = await apiClient.healthCheck();
            console.log('✅ Backend API is connected:', health);
        }
    } catch (error) {
        console.warn('⚠️ Backend API not available. Running in standalone mode.');
    }
});
