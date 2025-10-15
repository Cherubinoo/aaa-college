/**
 * Screenshot Monitoring System
 * Automatically captures screenshots during suspicious activities
 */

class ScreenshotMonitor {
    constructor(attemptId, examId) {
        this.attemptId = attemptId;
        this.examId = examId;
        this.videoElement = null;
        this.canvasElement = null;
        this.stream = null;
        this.screenshotCount = 0;
        this.isActive = false;
        this.randomInterval = null;
        this.minRandomInterval = 30000; // 30 seconds
        this.maxRandomInterval = 120000; // 2 minutes
        
        console.log('📸 Screenshot Monitor initialized');
    }

    /**
     * Initialize video stream for screenshots
     */
    async initialize() {
        try {
            // Request camera access
            this.stream = await navigator.mediaDevices.getUserMedia({
                video: {
                    width: { ideal: 1280 },
                    height: { ideal: 720 }
                },
                audio: false
            });

            // Create hidden video element
            this.videoElement = document.createElement('video');
            this.videoElement.style.display = 'none';
            this.videoElement.srcObject = this.stream;
            this.videoElement.autoplay = true;
            document.body.appendChild(this.videoElement);

            // Create hidden canvas for capture
            this.canvasElement = document.createElement('canvas');
            this.canvasElement.style.display = 'none';
            document.body.appendChild(this.canvasElement);

            // Wait for video to be ready
            await new Promise(resolve => {
                this.videoElement.onloadedmetadata = () => {
                    this.videoElement.play();
                    resolve();
                };
            });

            this.isActive = true;
            console.log('✅ Screenshot Monitor ready');
            
            // Start random screenshots
            this.startRandomScreenshots();
            
            // Setup event listeners
            this.setupEventListeners();
            
            return true;
        } catch (error) {
            console.error('❌ Failed to initialize screenshot monitor:', error);
            this.showNotification('Camera access required for proctoring', 'error');
            return false;
        }
    }

    /**
     * Setup event listeners for suspicious activities
     */
    setupEventListeners() {
        // Tab switch detection
        document.addEventListener('visibilitychange', () => {
            if (document.hidden) {
                this.captureScreenshot('tab_switch', 'User switched tabs');
            }
        });

        // Window blur (user clicked outside)
        window.addEventListener('blur', () => {
            this.captureScreenshot('window_blur', 'User clicked outside browser');
        });

        // Copy attempt
        document.addEventListener('copy', (e) => {
            this.captureScreenshot('copy_attempt', 'User attempted to copy');
        });

        // Paste attempt
        document.addEventListener('paste', (e) => {
            this.captureScreenshot('paste_attempt', 'User attempted to paste');
        });

        // Right click
        document.addEventListener('contextmenu', (e) => {
            this.captureScreenshot('right_click', 'User right-clicked');
        });

        // Keyboard shortcuts (Ctrl+C, Ctrl+V, etc.)
        document.addEventListener('keydown', (e) => {
            const suspiciousKeys = [
                { ctrl: true, key: 'c', action: 'copy_shortcut' },
                { ctrl: true, key: 'v', action: 'paste_shortcut' },
                { ctrl: true, key: 'x', action: 'cut_shortcut' },
                { ctrl: true, key: 'a', action: 'select_all' },
                { key: 'F12', action: 'devtools_attempt' },
                { ctrl: true, shift: true, key: 'I', action: 'devtools_attempt' },
                { ctrl: true, shift: true, key: 'J', action: 'devtools_attempt' },
                { ctrl: true, key: 'u', action: 'view_source' }
            ];

            for (let shortcut of suspiciousKeys) {
                if (
                    (!shortcut.ctrl || (e.ctrlKey || e.metaKey)) &&
                    (!shortcut.shift || e.shiftKey) &&
                    e.key.toLowerCase() === (shortcut.key || '').toLowerCase()
                ) {
                    this.captureScreenshot(
                        shortcut.action,
                        `Keyboard shortcut detected: ${shortcut.key}`
                    );
                    break;
                }
            }
        });

        // Full screen exit
        document.addEventListener('fullscreenchange', () => {
            if (!document.fullscreenElement) {
                this.captureScreenshot('fullscreen_exit', 'User exited fullscreen');
            }
        });

        // Print screen detection (limited support)
        document.addEventListener('keyup', (e) => {
            if (e.key === 'PrintScreen') {
                this.captureScreenshot('printscreen', 'Print screen key pressed');
            }
        });

        console.log('✅ Event listeners configured');
    }

    /**
     * Start taking random screenshots
     */
    startRandomScreenshots() {
        const scheduleNext = () => {
            const delay = Math.random() * 
                (this.maxRandomInterval - this.minRandomInterval) + 
                this.minRandomInterval;
            
            this.randomInterval = setTimeout(() => {
                this.captureScreenshot('random', 'Periodic monitoring screenshot');
                scheduleNext();
            }, delay);
        };

        scheduleNext();
        console.log('🔄 Random screenshot schedule started');
    }

    /**
     * Capture screenshot from video stream
     */
    async captureScreenshot(trigger, description) {
        if (!this.isActive || !this.videoElement || !this.canvasElement) {
            console.warn('⚠️ Screenshot monitor not active');
            return null;
        }

        try {
            // Set canvas dimensions to match video
            this.canvasElement.width = this.videoElement.videoWidth;
            this.canvasElement.height = this.videoElement.videoHeight;

            // Draw current video frame to canvas
            const context = this.canvasElement.getContext('2d');
            context.drawImage(
                this.videoElement,
                0, 0,
                this.canvasElement.width,
                this.canvasElement.height
            );

            // Convert to blob
            const blob = await new Promise(resolve => {
                this.canvasElement.toBlob(resolve, 'image/jpeg', 0.85);
            });

            this.screenshotCount++;
            const timestamp = new Date().toISOString();

            console.log(`📸 Screenshot #${this.screenshotCount} captured:`, trigger);

            // Send to server
            await this.uploadScreenshot(blob, trigger, description, timestamp);

            // Show notification
            this.showNotification(`Screenshot captured: ${trigger}`, 'info');

            return blob;
        } catch (error) {
            console.error('❌ Failed to capture screenshot:', error);
            return null;
        }
    }

    /**
     * Upload screenshot to server
     */
    async uploadScreenshot(blob, trigger, description, timestamp) {
        try {
            const formData = new FormData();
            formData.append('screenshot', blob, `screenshot_${this.screenshotCount}.jpg`);
            formData.append('attempt_id', this.attemptId);
            formData.append('exam_id', this.examId);
            formData.append('trigger', trigger);
            formData.append('description', description);
            formData.append('timestamp', timestamp);
            formData.append('screenshot_number', this.screenshotCount);

            const response = await fetch('/api/upload_screenshot', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (data.success) {
                console.log('✅ Screenshot uploaded:', data.filename);
            } else {
                console.error('❌ Upload failed:', data.error);
            }

            return data;
        } catch (error) {
            console.error('❌ Error uploading screenshot:', error);
            return { success: false, error: error.message };
        }
    }

    /**
     * Manually trigger screenshot
     */
    manualCapture(reason = 'Manual capture') {
        this.captureScreenshot('manual', reason);
    }

    /**
     * Stop screenshot monitoring
     */
    stop() {
        this.isActive = false;

        // Clear random interval
        if (this.randomInterval) {
            clearTimeout(this.randomInterval);
            this.randomInterval = null;
        }

        // Stop video stream
        if (this.stream) {
            this.stream.getTracks().forEach(track => track.stop());
            this.stream = null;
        }

        // Remove elements
        if (this.videoElement) {
            this.videoElement.remove();
            this.videoElement = null;
        }

        if (this.canvasElement) {
            this.canvasElement.remove();
            this.canvasElement = null;
        }

        console.log('🛑 Screenshot Monitor stopped');
    }

    /**
     * Show notification to user
     */
    showNotification(message, type = 'info') {
        // Check if notification container exists
        let container = document.getElementById('screenshot-notifications');
        
        if (!container) {
            container = document.createElement('div');
            container.id = 'screenshot-notifications';
            container.style.cssText = `
                position: fixed;
                top: 20px;
                right: 20px;
                z-index: 10000;
                max-width: 350px;
            `;
            document.body.appendChild(container);
        }

        // Create notification
        const notification = document.createElement('div');
        notification.className = `screenshot-notification ${type}`;
        notification.style.cssText = `
            background: ${type === 'error' ? '#ff4444' : type === 'success' ? '#44ff44' : '#4444ff'};
            color: white;
            padding: 12px 20px;
            margin-bottom: 10px;
            border-radius: 8px;
            box-shadow: 0 4px 12px rgba(0,0,0,0.3);
            animation: slideIn 0.3s ease-out;
            font-size: 14px;
        `;
        notification.textContent = `📸 ${message}`;
        
        container.appendChild(notification);

        // Auto remove after 3 seconds
        setTimeout(() => {
            notification.style.animation = 'slideOut 0.3s ease-in';
            setTimeout(() => notification.remove(), 300);
        }, 3000);
    }

    /**
     * Get statistics
     */
    getStats() {
        return {
            totalScreenshots: this.screenshotCount,
            isActive: this.isActive,
            examId: this.examId,
            attemptId: this.attemptId
        };
    }
}

// Add CSS animations
const style = document.createElement('style');
style.textContent = `
    @keyframes slideIn {
        from {
            transform: translateX(400px);
            opacity: 0;
        }
        to {
            transform: translateX(0);
            opacity: 1;
        }
    }

    @keyframes slideOut {
        from {
            transform: translateX(0);
            opacity: 1;
        }
        to {
            transform: translateX(400px);
            opacity: 0;
        }
    }
`;
document.head.appendChild(style);

// Export for use in other scripts
window.ScreenshotMonitor = ScreenshotMonitor;

console.log('✅ Screenshot Monitor module loaded');
