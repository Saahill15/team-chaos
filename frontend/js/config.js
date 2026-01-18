/**
 * TESS - Configuration File
 * Centralized API configuration for easy network setup
 */

const TESS_CONFIG = {
    // Server Configuration
    // Change this to your server's IP address when accessing from another PC
    SERVER_IP: '192.168.0.217',  // Current server IP
    SERVER_PORT: 5001,
    
    // Environment (change to 'network' when accessing from another PC)
    MODE: 'local',  // 'local' or 'network'
    
    // Get the correct API base URL based on mode
    get API_BASE_URL() {
        if (this.MODE === 'local') {
            return `http://localhost:${this.SERVER_PORT}/api`;
        } else {
            return `http://${this.SERVER_IP}:${this.SERVER_PORT}/api`;
        }
    },
    
    // Other settings
    REFRESH_INTERVAL: 30000,  // 30 seconds
    DEFAULT_STUDENT_ID: 'STU10001',
    
    // Feature flags
    ENABLE_AUTO_REFRESH: true,
    ENABLE_ANIMATIONS: true,
    
    // Display
    MAX_ALERTS: 5,
    MAX_RECORDS: 10,
    
    // Chart colors
    COLORS: {
        primary: '#667eea',
        success: '#10b981',
        warning: '#f59e0b',
        danger: '#ef4444',
        info: '#3b82f6'
    }
};

// Quick setup helper
TESS_CONFIG.setNetworkMode = function(serverIP = null) {
    this.MODE = 'network';
    if (serverIP) {
        this.SERVER_IP = serverIP;
    }
    console.log(`🌐 Network Mode Enabled: ${this.API_BASE_URL}`);
};

TESS_CONFIG.setLocalMode = function() {
    this.MODE = 'local';
    console.log(`🏠 Local Mode Enabled: ${this.API_BASE_URL}`);
};

// Log current configuration
console.log('📊 TESS Configuration Loaded');
console.log(`Mode: ${TESS_CONFIG.MODE}`);
console.log(`API URL: ${TESS_CONFIG.API_BASE_URL}`);
