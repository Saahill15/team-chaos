/**
 * API Client for Team Chaos Backend
 * Handles all communication between frontend and backend server
 */

const API_BASE_URL = 'http://localhost:5000/api';

class TeamChaosAPI {
    constructor(baseURL = API_BASE_URL) {
        this.baseURL = baseURL;
    }

    /**
     * Generic fetch wrapper with error handling
     */
    async request(endpoint, options = {}) {
        const url = `${this.baseURL}${endpoint}`;
        
        const defaultOptions = {
            headers: {
                'Content-Type': 'application/json',
            },
        };

        const config = { ...defaultOptions, ...options };

        try {
            const response = await fetch(url, config);
            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.error || `HTTP ${response.status}`);
            }

            return data;
        } catch (error) {
            console.error(`API Error [${endpoint}]:`, error);
            throw error;
        }
    }

    // =====================================
    // Health Check
    // =====================================

    async healthCheck() {
        return this.request('/health');
    }

    // =====================================
    // Student Management
    // =====================================

    async getAllStudents() {
        return this.request('/students');
    }

    async getStudent(studentId) {
        return this.request(`/students/${studentId}`);
    }

    async checkEnrollment(studentId) {
        return this.request(`/students/${studentId}/enrolled`);
    }

    // =====================================
    // Multi-Factor Verification
    // =====================================

    async verifyAttendance(attendanceData) {
        return this.request('/verify-attendance', {
            method: 'POST',
            body: JSON.stringify(attendanceData)
        });
    }

    async batchVerifyAttendance(records) {
        return this.request('/verify-attendance/batch', {
            method: 'POST',
            body: JSON.stringify({ records })
        });
    }

    async getStatistics() {
        return this.request('/statistics');
    }

    async generateReport() {
        return this.request('/report');
    }

    // =====================================
    // ID Card Validation
    // =====================================

    async validateIDCard(qrCode, deviceId = 'D1') {
        return this.request('/validate-idcard', {
            method: 'POST',
            body: JSON.stringify({ qr_code: qrCode, device_id: deviceId })
        });
    }

    // =====================================
    // Fingerprint Validation
    // =====================================

    async validateFingerprint(studentId, fingerprintQuality, livenessPassed) {
        return this.request('/validate-fingerprint', {
            method: 'POST',
            body: JSON.stringify({
                student_id: studentId,
                fingerprint_quality: fingerprintQuality,
                liveness_passed: livenessPassed
            })
        });
    }

    // =====================================
    // Anomaly Detection
    // =====================================

    async detectAnomalies(records) {
        return this.request('/detect-anomalies', {
            method: 'POST',
            body: JSON.stringify({ records })
        });
    }
}

// Create singleton instance
const apiClient = new TeamChaosAPI();

// Export for use in other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { TeamChaosAPI, apiClient };
}
