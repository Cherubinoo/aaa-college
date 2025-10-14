/**
 * Advanced Audio Analysis Integration
 * Handles multi-person detection and noise level monitoring
 */

let advancedAudioActive = false;
let audioAnalysisInterval = null;
let suspiciousEventsCount = 0;

// Start advanced audio analysis
function startAdvancedAudioAnalysis() {
    if (advancedAudioActive) {
        console.log('Advanced audio analysis already active');
        return;
    }

    fetch('/api/start_advanced_audio', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            console.log('✅ Advanced audio analysis started');
            advancedAudioActive = true;
            
            // Start monitoring status
            audioAnalysisInterval = setInterval(updateAdvancedAudioStatus, 3000);
            
            // Show notification
            showAudioAnalysisNotification('Advanced audio monitoring active', 'info');
            
        } else {
            console.error('❌ Failed to start advanced audio analysis:', data.error);
            showAudioAnalysisNotification('Failed to start audio analysis: ' + data.error, 'error');
        }
    })
    .catch(error => {
        console.error('Error starting advanced audio analysis:', error);
        showAudioAnalysisNotification('Audio analysis connection error', 'error');
    });
}

// Stop advanced audio analysis
function stopAdvancedAudioAnalysis() {
    if (!advancedAudioActive) {
        return;
    }

    fetch('/api/stop_advanced_audio', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            console.log('Advanced audio analysis stopped');
            advancedAudioActive = false;
            
            if (audioAnalysisInterval) {
                clearInterval(audioAnalysisInterval);
                audioAnalysisInterval = null;
            }
            
            showAudioAnalysisNotification('Audio monitoring stopped', 'info');
        }
    })
    .catch(error => {
        console.error('Error stopping advanced audio analysis:', error);
    });
}

// Update advanced audio analysis status
function updateAdvancedAudioStatus() {
    if (!advancedAudioActive) {
        return;
    }

    fetch('/api/advanced_audio_status')
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            console.error('Audio analysis error:', data.error);
            return;
        }

        // Update UI with analysis data
        updateAudioAnalysisUI(data);
        
        // Check for new suspicious events
        if (data.suspicious_events > suspiciousEventsCount) {
            const newEvents = data.suspicious_events - suspiciousEventsCount;
            suspiciousEventsCount = data.suspicious_events;
            
            handleSuspiciousAudioEvent(newEvents);
        }
    })
    .catch(error => {
        console.error('Error getting audio analysis status:', error);
    });
}

// Update audio analysis UI
function updateAudioAnalysisUI(data) {
    // Create or update audio analysis status display
    let statusDiv = document.getElementById('audio-analysis-status');
    if (!statusDiv) {
        statusDiv = document.createElement('div');
        statusDiv.id = 'audio-analysis-status';
        statusDiv.className = 'audio-analysis-panel';
        statusDiv.innerHTML = `
            <div class="analysis-header">
                <h4>🎤 Audio Analysis</h4>
                <span class="analysis-indicator" id="analysis-indicator">●</span>
            </div>
            <div class="analysis-stats">
                <div class="stat-item">
                    <span class="stat-label">Speakers:</span>
                    <span class="stat-value" id="speaker-count">-</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">Noise Level:</span>
                    <span class="stat-value" id="noise-level">-</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">Voice Activity:</span>
                    <span class="stat-value" id="voice-activity">-</span>
                </div>
                <div class="stat-item">
                    <span class="stat-label">Suspicious Events:</span>
                    <span class="stat-value" id="suspicious-count">-</span>
                </div>
            </div>
        `;
        
        // Add to page (try to find a good location)
        const container = document.querySelector('.container') || document.body;
        container.appendChild(statusDiv);
    }

    // Update indicator
    const indicator = document.getElementById('analysis-indicator');
    if (indicator) {
        indicator.style.color = data.analysis_active ? '#4CAF50' : '#f44336';
    }

    // Update stats
    if (data.total_analyses > 0) {
        document.getElementById('speaker-count').textContent = 
            data.average_speakers ? data.average_speakers.toFixed(1) : '0';
        
        document.getElementById('noise-level').textContent = 
            data.average_noise_level_db ? data.average_noise_level_db.toFixed(1) + 'dB' : 'N/A';
        
        document.getElementById('voice-activity').textContent = 
            data.voice_activity_rate ? (data.voice_activity_rate * 100).toFixed(1) + '%' : '0%';
        
        document.getElementById('suspicious-count').textContent = data.suspicious_events || '0';
    }
}

// Handle suspicious audio events
function handleSuspiciousAudioEvent(newEventCount) {
    console.warn(`🚨 ${newEventCount} new suspicious audio event(s) detected!`);
    
    // Show warning notification
    showAudioAnalysisNotification(
        `⚠️ Suspicious audio activity detected! (${newEventCount} new events)`, 
        'warning'
    );
    
    // Add visual warning indicator
    addSuspiciousActivityIndicator();
    
    // Log to snapshot system
    logSuspiciousAudioActivity(newEventCount);
}

// Show audio analysis notification
function showAudioAnalysisNotification(message, type = 'info') {
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `audio-notification audio-notification-${type}`;
    notification.innerHTML = `
        <div class="notification-content">
            <span class="notification-icon">${getNotificationIcon(type)}</span>
            <span class="notification-message">${message}</span>
        </div>
    `;
    
    // Add to page
    document.body.appendChild(notification);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.parentNode.removeChild(notification);
        }
    }, 5000);
}

// Get notification icon based on type
function getNotificationIcon(type) {
    switch (type) {
        case 'error': return '❌';
        case 'warning': return '⚠️';
        case 'success': return '✅';
        default: return 'ℹ️';
    }
}

// Add suspicious activity indicator
function addSuspiciousActivityIndicator() {
    let indicator = document.getElementById('suspicious-indicator');
    if (!indicator) {
        indicator = document.createElement('div');
        indicator.id = 'suspicious-indicator';
        indicator.className = 'suspicious-activity-indicator';
        indicator.innerHTML = '🚨 Suspicious Audio Activity Detected';
        
        // Add to top of page
        document.body.insertBefore(indicator, document.body.firstChild);
    }
    
    // Flash effect
    indicator.style.animation = 'flash 1s ease-in-out 3';
    
    // Remove after 10 seconds
    setTimeout(() => {
        if (indicator.parentNode) {
            indicator.parentNode.removeChild(indicator);
        }
    }, 10000);
}

// Log suspicious audio activity to snapshot system
function logSuspiciousAudioActivity(eventCount) {
    const snapshotData = {
        type: 'suspicious_audio',
        message: `Suspicious audio activity detected: ${eventCount} events`,
        timestamp: new Date().toISOString(),
        details: {
            event_count: eventCount,
            analysis_active: advancedAudioActive
        }
    };
    
    // Send to snapshot API if available
    if (typeof logSnapshot === 'function') {
        logSnapshot('SUSPICIOUS_AUDIO', snapshotData.message, snapshotData.details);
    } else {
        // Fallback: send directly to snapshot API
        fetch('/api/snapshot', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(snapshotData)
        }).catch(error => {
            console.error('Error logging suspicious audio activity:', error);
        });
    }
}

// Initialize advanced audio analysis when page loads
document.addEventListener('DOMContentLoaded', function() {
    console.log('Advanced audio analysis module loaded');
    
    // Add CSS styles
    addAudioAnalysisStyles();
});

// Add CSS styles for audio analysis UI
function addAudioAnalysisStyles() {
    const style = document.createElement('style');
    style.textContent = `
        .audio-analysis-panel {
            position: fixed;
            top: 10px;
            right: 10px;
            background: rgba(0, 0, 0, 0.8);
            color: white;
            padding: 15px;
            border-radius: 8px;
            font-family: monospace;
            font-size: 12px;
            z-index: 1000;
            min-width: 200px;
        }
        
        .analysis-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
            border-bottom: 1px solid #333;
            padding-bottom: 5px;
        }
        
        .analysis-header h4 {
            margin: 0;
            font-size: 14px;
        }
        
        .analysis-indicator {
            font-size: 16px;
            animation: pulse 2s infinite;
        }
        
        .analysis-stats {
            display: flex;
            flex-direction: column;
            gap: 5px;
        }
        
        .stat-item {
            display: flex;
            justify-content: space-between;
        }
        
        .stat-label {
            color: #ccc;
        }
        
        .stat-value {
            color: #4CAF50;
            font-weight: bold;
        }
        
        .audio-notification {
            position: fixed;
            top: 50px;
            right: 10px;
            padding: 10px 15px;
            border-radius: 5px;
            color: white;
            font-weight: bold;
            z-index: 1001;
            animation: slideIn 0.3s ease-out;
        }
        
        .audio-notification-info {
            background: #2196F3;
        }
        
        .audio-notification-warning {
            background: #FF9800;
        }
        
        .audio-notification-error {
            background: #f44336;
        }
        
        .audio-notification-success {
            background: #4CAF50;
        }
        
        .notification-content {
            display: flex;
            align-items: center;
            gap: 8px;
        }
        
        .suspicious-activity-indicator {
            position: fixed;
            top: 0;
            left: 0;
            right: 0;
            background: #f44336;
            color: white;
            text-align: center;
            padding: 10px;
            font-weight: bold;
            z-index: 1002;
        }
        
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        
        @keyframes slideIn {
            from { transform: translateX(100%); }
            to { transform: translateX(0); }
        }
        
        @keyframes flash {
            0%, 100% { background: #f44336; }
            50% { background: #ff6b6b; }
        }
    `;
    
    document.head.appendChild(style);
}

// Export functions for global use
window.startAdvancedAudioAnalysis = startAdvancedAudioAnalysis;
window.stopAdvancedAudioAnalysis = stopAdvancedAudioAnalysis;
window.updateAdvancedAudioStatus = updateAdvancedAudioStatus;
