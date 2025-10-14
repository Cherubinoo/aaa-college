// static/script.js
console.log('Script loaded successfully');

// Global variables
let currentProblem = null;
let problems = {};
let completedProblems = new Set();
let questionTimer;
let overallTestTimer;
let remainingTime = 5 * 60; // 5 minutes in seconds
let isBlocked = false;
let warnings = 0;
const maxWarnings = 3;
let userRole = null;
let codeMirrorInstance;
let monitoringActive = false;
let sessionId = null;

// Fetch user role from server
async function fetchUserRole() {
    try {
        const response = await fetch('/api/user_role');
        const data = await response.json();
        userRole = data.role;
        console.log(`User role fetched: ${userRole}`);
        updateSecurityIndicator();
    } catch (error) {
        console.error('Error fetching user role:', error);
        showMessage('Error fetching user role. Assuming candidate mode.', 'error');
        userRole = 'candidate';
        updateSecurityIndicator();
    }
}

// Update security indicator based on role
function updateSecurityIndicator() {
    const indicator = document.getElementById('securityIndicator');
    if (userRole === 'candidate') {
        indicator.classList.add('secure');
        indicator.innerHTML = '<i class="fas fa-shield-alt"></i> Anti-Cheat Active';
    } else {
        indicator.classList.remove('secure');
        indicator.classList.add('no-anti-cheat');
        indicator.innerHTML = '<i class="fas fa-shield-alt"></i> Developer Mode: No Restrictions';
    }
}

// Start 5-minute question timer
function startQuestionTimer() {
    if (userRole !== 'candidate') {
        console.log('Question timer disabled for non-candidate role');
        return;
    }
    clearTimeout(questionTimer);
    const fiveMinutes = 5 * 60 * 1000;
    questionTimer = setTimeout(() => {
        blockQuestions();
    }, fiveMinutes);
}

function blockQuestions() {
    const problemList = document.getElementById('problemList');
    if (problemList) {
        problemList.innerHTML = '<p style="color: red; text-align: center;">Time is up! Questions are now blocked.</p>';
    }
    showMessage('Time is up! Questions are now blocked.', 'error');
}

// Video and Audio Monitoring Functions
async function startMonitoring() {
    if (userRole !== 'candidate') {
        console.log('Monitoring disabled for non-candidate role');
        return;
    }
    
    try {
        sessionId = `exam_${new Date().toISOString().replace(/[:.]/g, '-')}`;
        
        const response = await fetch('/api/start_monitoring', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ session_id: sessionId })
        });
        
        const result = await response.json();
        
        if (result.success) {
            monitoringActive = true;
            showMessage('Video and audio monitoring started!', 'info');
            updateMonitoringIndicator();
            console.log('Monitoring started:', result.session_id);
        } else {
            showMessage('Failed to start monitoring: ' + result.error, 'error');
        }
    } catch (error) {
        console.error('Error starting monitoring:', error);
        showMessage('Error starting monitoring. Please check camera and microphone permissions.', 'error');
    }
}

async function stopMonitoring() {
    if (!monitoringActive) {
        return;
    }
    
    try {
        const response = await fetch('/api/stop_monitoring', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            }
        });
        
        const result = await response.json();
        
        if (result.success) {
            monitoringActive = false;
            showMessage('Monitoring stopped successfully!', 'info');
            updateMonitoringIndicator();
            console.log('Monitoring stopped:', result.monitoring_data);
        } else {
            showMessage('Failed to stop monitoring: ' + result.error, 'error');
        }
    } catch (error) {
        console.error('Error stopping monitoring:', error);
        showMessage('Error stopping monitoring.', 'error');
    }
}

async function getMonitoringStatus() {
    try {
        const response = await fetch('/api/monitoring_status');
        const status = await response.json();
        
        monitoringActive = status.video_monitoring || status.audio_monitoring;
        updateMonitoringIndicator();
        
        return status;
    } catch (error) {
        console.error('Error getting monitoring status:', error);
        return null;
    }
}

function updateMonitoringIndicator() {
    const indicator = document.getElementById('securityIndicator');
    if (monitoringActive) {
        indicator.classList.add('monitoring-active');
        indicator.innerHTML = '<i class="fas fa-video"></i> <i class="fas fa-microphone"></i> Monitoring Active';
    } else if (userRole === 'candidate') {
        indicator.classList.remove('monitoring-active');
        indicator.classList.add('secure');
        indicator.innerHTML = '<i class="fas fa-shield-alt"></i> Anti-Cheat Active';
    } else {
        indicator.classList.remove('monitoring-active', 'secure');
        indicator.classList.add('no-anti-cheat');
        indicator.innerHTML = '<i class="fas fa-shield-alt"></i> Developer Mode: No Restrictions';
    }
}

// Start 15-minute overall test timer
function startOverallTestTimer() {
    if (userRole !== 'candidate') {
        console.log('Overall test timer disabled for non-candidate role');
        return;
    }
    const timerElement = document.createElement('div');
    timerElement.id = 'testTimer';
    timerElement.style.position = 'fixed';
    timerElement.style.top = '10px';
    timerElement.style.right = '10px';
    timerElement.style.backgroundColor = '#ff4757';
    timerElement.style.color = 'white';
    timerElement.style.padding = '10px 20px';
    timerElement.style.borderRadius = '5px';
    timerElement.style.fontSize = '16px';
    timerElement.style.zIndex = '1000';
    document.body.appendChild(timerElement);

    function updateTimerDisplay() {
        const minutes = Math.floor(remainingTime / 60);
        const seconds = remainingTime % 60;
        timerElement.textContent = `Time Remaining: ${minutes}:${seconds < 10 ? '0' : ''}${seconds}`;
    }

    updateTimerDisplay();

    overallTestTimer = setInterval(() => {
        remainingTime--;
        updateTimerDisplay();

        if (remainingTime <= 0) {
            clearInterval(overallTestTimer);
            try { autoSubmitOnExpiry(); } catch (e) { console.error('Auto-submit error:', e); }
            blockAllTests();
        }
    }, 1000);
}

function blockAllTests() {
    console.log('Blocking all tests - exam time expired');
    
    const problemList = document.getElementById('problemList');
    if (problemList) {
        problemList.innerHTML = '<p style="color: red; text-align: center;">Testing time is over! All tests are now blocked.</p>';
    }
    showMessage('Testing time is over! All tests are now blocked.', 'error');
    
    const timerElement = document.getElementById('testTimer');
    if (timerElement) {
        timerElement.remove();
    }
    
    // Lock editor and controls after expiry
    try {
        if (codeMirrorInstance) {
            codeMirrorInstance.setOption('readOnly', true);
        }
        ['runCode','testCode','resetCode'].forEach(id => {
            const btn = document.getElementById(id);
            if (btn) btn.disabled = true;
        });
    } catch (e) {
        console.warn('Failed to lock editor after expiry', e);
    }
    
    // Stop monitoring when exam time expires
    if (monitoringActive) {
        console.log('Stopping monitoring due to exam time expiry...');
        stopMonitoring().then(() => {
            console.log('Monitoring stopped successfully after exam expiry');
        }).catch(error => {
            console.error('Failed to stop monitoring after exam expiry:', error);
        });
    }
}

// Admin controls for timers
function setupAdminTimerControls() {
    if (userRole !== 'developer') return;

    const controlsDiv = document.createElement('div');
    controlsDiv.id = 'timerControls';
    controlsDiv.style.position = 'fixed';
    controlsDiv.style.top = '50px';
    controlsDiv.style.right = '10px';
    controlsDiv.style.backgroundColor = '#28a745';
    controlsDiv.style.color = 'white';
    controlsDiv.style.padding = '10px';
    controlsDiv.style.borderRadius = '5px';
    controlsDiv.innerHTML = `
        <button id="pauseTimer" class="btn btn-small">Pause Timer</button>
        <button id="resetTimer" class="btn btn-small">Reset Timer</button>
    `;
    document.body.appendChild(controlsDiv);

    document.getElementById('pauseTimer').addEventListener('click', () => {
        if (overallTestTimer) {
            clearInterval(overallTestTimer);
            overallTestTimer = null;
            showMessage('Overall timer paused.', 'info');
        }
        if (questionTimer) {
            clearTimeout(questionTimer);
            questionTimer = null;
            showMessage('Question timer paused.', 'info');
        }
    });

    document.getElementById('resetTimer').addEventListener('click', () => {
        remainingTime = 30 * 60;
        startOverallTestTimer();
        startQuestionTimer();
        showMessage('Timers reset.', 'info');
    });

    // Add Complete Exam button for testing
    const completeExamBtn = document.createElement('button');
    completeExamBtn.id = 'completeExam';
    completeExamBtn.className = 'btn btn-small';
    completeExamBtn.textContent = 'Complete Exam & Generate Report';
    completeExamBtn.style.backgroundColor = '#dc3545';
    completeExamBtn.addEventListener('click', async () => {
        if (confirm('Are you sure you want to complete the exam and generate a performance report?')) {
            await generatePerformanceReport();
        }
    });
    controlsDiv.appendChild(completeExamBtn);
    
    // Add Stop Monitoring button for testing
    const stopMonitoringBtn = document.createElement('button');
    stopMonitoringBtn.id = 'stopMonitoringBtn';
    stopMonitoringBtn.className = 'btn btn-small';
    stopMonitoringBtn.textContent = 'Stop Monitoring';
    stopMonitoringBtn.style.backgroundColor = '#ffc107';
    stopMonitoringBtn.addEventListener('click', async () => {
        if (confirm('Are you sure you want to stop video and audio monitoring?')) {
            await stopMonitoring();
            showMessage('Monitoring stopped manually by developer.', 'info');
        }
    });
    controlsDiv.appendChild(stopMonitoringBtn);
}

function blockCopyPaste() {
    if (userRole !== 'candidate') {
        console.log('Copy-paste blocking disabled for non-candidate role:', userRole);
        return;
    }
    console.log('Setting up copy-paste blocking for candidate...');

    // Ensure CodeMirror instance exists
    if (!codeMirrorInstance) {
        console.error('CodeMirror instance not initialized');
        showMessage('Error: Code editor not initialized. Please refresh the page.', 'error');
        return;
    }

    // Get the CodeMirror input field (textarea)
    const codeMirrorInput = codeMirrorInstance.getInputField();
    if (!codeMirrorInput) {
        console.error('CodeMirror input field not found');
        showMessage('Error: Code editor input not found. Please refresh.', 'error');
        return;
    }

    // Track editor content
    let editorContent = codeMirrorInstance.getValue();

    // Copy: Allow copying selected text
    codeMirrorInput.addEventListener('copy', (e) => {
        console.log('Copy action detected');
        const selectedText = codeMirrorInstance.getSelection();
        if (selectedText) {
            e.clipboardData.setData('text/plain', selectedText);
            e.preventDefault();
            showMessage('Code copied within editor.', 'info');
        } else {
            e.preventDefault();
            showMessage('No text selected to copy.', 'error');
        }
    }, { capture: true });

    // Cut: Block completely
    codeMirrorInput.addEventListener('cut', (e) => {
        console.log('Cut action detected');
        e.preventDefault();
        showMessage('Cutting is not allowed!', 'error');
        captureAndSendSnapshot('copy_paste', 'Cut action detected');
    }, { capture: true });

    // Paste: Block external content, allow internal
    codeMirrorInput.addEventListener('paste', (e) => {
        console.log('Paste action detected');
        const pastedContent = e.clipboardData ? e.clipboardData.getData('text') : '';
        if (!pastedContent) {
            e.preventDefault();
            showMessage('No content to paste.', 'error');
            return;
        }
        // Check if pasted content exists in editor (case-sensitive, exact match)
        if (!editorContent.includes(pastedContent)) {
            e.preventDefault();
            showMessage('Pasting external content is not allowed!', 'error');
            captureAndSendSnapshot('copy_paste', 'Paste external content detected', pastedContent);
        } else {
            showMessage('Pasting within editor allowed.', 'info');
        }
    }, { capture: true });

    // Update editor content on change
    codeMirrorInstance.on('change', () => {
        editorContent = codeMirrorInstance.getValue();
        console.log('Editor content updated');
    });

    console.log('Copy-paste event listeners bound successfully');
}

function detectTabSwitch() {
    if (userRole !== 'candidate') {
        console.log('Tab switch detection disabled for non-candidate role');
        return;
    }
    console.log('Setting up tab switch detection...');
    let tabSwitchTimeout;

    document.addEventListener('visibilitychange', () => {
        if (document.hidden && userRole === 'candidate') {
            console.log('Tab switch detected, starting grace period...');
            tabSwitchTimeout = setTimeout(() => {
                warnings++;
                showMessage(`Warning ${warnings}/${maxWarnings}: Do not switch tabs!`, 'error');
                captureAndSendSnapshot('tab', 'Tab switch detected after grace period');
                if (warnings >= maxWarnings) {
                    blockUserTemporarily();
                }
            }, 2000);
        } else {
            clearTimeout(tabSwitchTimeout);
        }
    });

    // Immediate fallback using window blur (fires as soon as tab loses focus)
    window.addEventListener('blur', () => {
        if (userRole !== 'candidate') return;
        console.log('Window blur detected - issuing immediate warning');
        warnings++;
        showMessage(`Warning ${warnings}/${maxWarnings}: Do not switch tabs!`, 'error');
        captureAndSendSnapshot('tab', 'Window blur detected');
        if (warnings >= maxWarnings) {
            blockUserTemporarily();
        }
    });
}

function blockRefresh() {
    if (userRole !== 'candidate') {
        console.log('Refresh blocking disabled for non-candidate role');
        return;
    }
    console.log('Setting up refresh blocking...');
    window.addEventListener('beforeunload', (e) => {
        e.preventDefault();
        e.returnValue = '';
        showMessage('Page refresh is blocked during the test.', 'error');
    });
}

async function captureAndSendSnapshot(folder, reason, clipboardContent = null) {
    if (userRole !== 'candidate') return;
    try {
        // Ensure snapshot is taken 2 seconds after the trigger
        await new Promise(resolve => setTimeout(resolve, 2000));
        if (typeof html2canvas !== 'function') {
            console.warn('html2canvas not loaded; sending snapshot without screenshot');
            return takeSnapshot(folder, reason, clipboardContent, null);
        }
        const canvas = await html2canvas(document.body, { useCORS: true, logging: false, windowWidth: document.documentElement.scrollWidth, windowHeight: document.documentElement.scrollHeight });
        const dataUrl = canvas.toDataURL('image/png');
        return takeSnapshot(folder, reason, clipboardContent, dataUrl);
    } catch (err) {
        console.error('Error capturing screenshot:', err);
        return takeSnapshot(folder, reason, clipboardContent, null);
    }
}

function takeSnapshot(folder, reason, clipboardContent = null, screenshot = null) {
    if (userRole !== 'candidate') return;

    console.log('Taking snapshot:', { folder, reason, clipboardContent, hasScreenshot: !!screenshot });
    fetch('/api/snapshot', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            folder: folder,
            reason: reason,
            clipboardContent: clipboardContent,
            timestamp: new Date().toISOString(),
            screenshot: screenshot
        }),
    }).then(response => {
        if (!response.ok) {
            console.error('Snapshot request failed:', response.status);
        } else {
            response.json().then((data) => {
                console.log('Snapshot logged successfully', data && data.image_url ? `Saved: ${data.image_url}` : '');
            }).catch(() => console.log('Snapshot logged successfully'));
        }
    }).catch(error => {
        console.error('Error taking snapshot:', error);
    });
}

function blockUserTemporarily() {
    isBlocked = true;
    const blockSeconds = 30;
    let remaining = blockSeconds;

    // Create overlay
    let overlay = document.getElementById('blockOverlay');
    if (!overlay) {
        overlay = document.createElement('div');
        overlay.id = 'blockOverlay';
        overlay.className = 'block-overlay';
        overlay.innerHTML = `
            <div class="overlay-content">
                <div class="countdown-pie" id="countdownPie" data-remaining="${remaining}"></div>
                <div class="overlay-message">You are temporarily blocked due to multiple warnings.</div>
                <div class="overlay-message">Please wait until the timer finishes.</div>
            </div>
        `;
        document.body.appendChild(overlay);
    }

    const pie = overlay.querySelector('#countdownPie');
    function renderPie(sec) {
        const fraction = sec / blockSeconds;
        const deg = Math.max(0, Math.min(360, Math.round(360 * fraction)));
        pie.style.background = `conic-gradient(#dc3545 ${deg}deg, #444 ${deg}deg)`;
        pie.setAttribute('data-remaining', `${sec}`);
    }
    renderPie(remaining);

    const interval = setInterval(() => {
        remaining -= 1;
        renderPie(remaining);
        if (remaining <= 0) {
            clearInterval(interval);
            isBlocked = false;
            warnings = 0;
            if (overlay && overlay.parentNode) overlay.parentNode.removeChild(overlay);
            showMessage('You can continue now.', 'success');
        }
    }, 1000);
}

function initializeAntiCheating() {
    if (userRole !== 'candidate') {
        console.log('Anti-cheating features disabled for non-candidate role');
        showMessage('Anti-cheating features disabled.', 'info');
        return;
    }
    console.log('Initializing anti-cheating features...');
    blockCopyPaste();
    detectTabSwitch();
    blockRefresh();
}

// Initialize CodeMirror
document.addEventListener('DOMContentLoaded', function() {
    const codeEditorElement = document.getElementById('codeEditor');
    if (!codeEditorElement) {
        console.error('Code editor textarea not found');
        showMessage('Error: Code editor not found. Please refresh.', 'error');
        return;
    }
    if (!codeMirrorInstance) {
        codeMirrorInstance = CodeMirror.fromTextArea(codeEditorElement, {
            mode: 'python',
            theme: 'dracula',
            lineNumbers: true,
            autoCloseBrackets: true,
            matchBrackets: true,
            indentUnit: 4,
            tabSize: 4,
            smartIndent: true
        });
    }

    document.addEventListener('problemSelected', function(event) {
        const { starterCode } = event.detail;
        codeMirrorInstance.setValue(starterCode);
    });

    fetchUserRole().then(() => {
        loadProblems();
        setupEventListeners();
        loadProgress();
        if (userRole === 'candidate') {
            initializeAntiCheating();
            // Start monitoring when exam begins
            startMonitoring();
        }
        startQuestionTimer();
        startOverallTestTimer();
        setupAdminTimerControls();
    });
});

async function loadProblems() {
    try {
        const response = await fetch('/api/problems');
        problems = await response.json();
        renderProblemList();
        updateProgress();
    } catch (error) {
        console.error('Error loading problems:', error);
        showMessage('Error loading problems. Please refresh the page.', 'error');
    }
}

function renderProblemList() {
    const problemList = document.getElementById('problemList');
    problemList.innerHTML = '';
    
    if (userRole === 'candidate' && remainingTime <= 0) {
        problemList.innerHTML = '<p style="color: red; text-align: center;">Testing time is over! All tests are now blocked.</p>';
        return;
    }

    Object.keys(problems).forEach(problemId => {
        const problem = problems[problemId];
        const problemItem = document.createElement('div');
        problemItem.className = 'problem-item';
        if (completedProblems.has(parseInt(problemId))) {
            problemItem.classList.add('completed');
        }
        
        problemItem.innerHTML = `
            <span class="problem-number">${problemId}.</span>
            <span class="problem-title">${problem.title}</span>
        `;
        
        problemItem.addEventListener('click', () => selectProblem(parseInt(problemId)));
        problemList.appendChild(problemItem);
    });

    if (userRole === 'developer') {
        problemList.insertAdjacentHTML('beforebegin', '<p style="color: green;">Developer mode: No restrictions applied.</p>');
    }
}

function selectProblem(problemId) {
    currentProblem = problemId;
    const problem = problems[problemId];
    
    document.querySelectorAll('.problem-item').forEach(item => {
        item.classList.remove('active');
    });
    document.querySelector(`.problem-item:nth-child(${problemId})`).classList.add('active');
    
    document.getElementById('problemDescription').innerHTML = `
        <h2>Problem ${problemId}: ${problem.title}</h2>
        <p>${problem.description}</p>
        <div class="test-cases-preview">
            <h4>Test Cases:</h4>
            ${problem.test_cases.map((testCase, index) => `
                <div class="test-case-preview">
                    Test ${index + 1}: ${testCase.description}
                </div>
            `).join('')}
        </div>
    `;
    
    codeMirrorInstance.setValue(problem.starter_code);
    document.getElementById('testResults').style.display = 'none';
    document.getElementById('output').textContent = '';
    startQuestionTimer();
}

function setupEventListeners() {
    document.getElementById('runCode').addEventListener('click', runCode);
    document.getElementById('testCode').addEventListener('click', testCode);
    document.getElementById('resetCode').addEventListener('click', resetCode);
    document.getElementById('clearOutput').addEventListener('click', clearOutput);
    
    const progressButton = document.createElement('button');
    progressButton.className = 'btn btn-primary';
    progressButton.textContent = 'View Progress';
    progressButton.style.margin = '10px';
    progressButton.addEventListener('click', () => {
        document.getElementById('progressModal').style.display = 'block';
    });
    document.querySelector('.editor-area').prepend(progressButton);
    
    document.addEventListener('keydown', function(e) {
        if (e.ctrlKey || e.metaKey) {
            if (e.key === 'Enter') {
                e.preventDefault();
                if (e.shiftKey) {
                    testCode();
                } else {
                    runCode();
                }
            }
        }
    });
}

async function runCode() {
    if (isBlocked) {
        showMessage('You are temporarily blocked. Please wait.', 'error');
        return;
    }
    const code = codeMirrorInstance.getValue();
    if (!code.trim()) {
        showMessage('Please enter some code to run.', 'error');
        return;
    }
    
    showLoading('runCode');
    
    try {
        const response = await fetch('/api/run', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ code: code })
        });
        
        const result = await response.json();
        displayOutput(result);
    } catch (error) {
        console.error('Error running code:', error);
        showMessage('Error running code. Please try again.', 'error');
    } finally {
        hideLoading('runCode');
    }
}

async function testCode() {
    if (isBlocked) {
        showMessage('You are temporarily blocked. Please wait.', 'error');
        return;
    }
    if (!currentProblem) {
        showMessage('Please select a problem first.', 'error');
        return;
    }
    
    const code = codeMirrorInstance.getValue();
    if (!code.trim()) {
        showMessage('Please enter some code to test.', 'error');
        return;
    }
    
    showLoading('testCode');
    
    try {
        const response = await fetch('/api/execute', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ 
                code: code,
                problem_id: currentProblem
            })
        });
        
        const result = await response.json();
        displayTestResults(result);
        
        if (result.passed_tests === result.total_tests && result.total_tests > 0) {
            completedProblems.add(currentProblem);
            saveProgress();
            showMessage('Congratulations! All tests passed! 🎉', 'success');
            renderProblemList();
            updateProgress();
        }
        
    } catch (error) {
        console.error('Error testing code:', error);
        showMessage('Error testing code. Please try again.', 'error');
    } finally {
        hideLoading('testCode');
    }
}

function displayOutput(result) {
    const output = document.getElementById('output');
    
    if (result.success) {
        output.textContent = result.output || 'Code executed successfully (no output)';
        output.style.color = '#d4d4d4';
    } else {
        output.textContent = `Error: ${result.error}`;
        output.style.color = '#f48771';
    }
}

function displayTestResults(result) {
    const testResults = document.getElementById('testResults');
    const testSummary = document.getElementById('testSummary');
    const testCases = document.getElementById('testCases');
    const analysis = result.analysis;
    
    testResults.style.display = 'block';
    
    testSummary.innerHTML = `
        <span style="color: ${result.passed_tests === result.total_tests ? '#28a745' : '#dc3545'}">
            ${result.passed_tests}/${result.total_tests} tests passed
        </span>
    `;
    
    testCases.innerHTML = '';
    if (analysis) {
        const analysisBlock = document.createElement('div');
        analysisBlock.className = 'test-case analysis';
        analysisBlock.innerHTML = `
            <div class="test-case-header">
                <span class="test-case-title">Complexity Analysis</span>
                <span class="test-case-status">
                    Time: ${analysis.estimated_time_complexity} | Space: ${analysis.estimated_space_complexity}
                </span>
            </div>
            <div class="test-case-details">
                Lines: ${analysis.lines_of_code}; Functions: ${analysis.num_functions}; Max loop depth: ${analysis.max_loop_nesting}; Recursion: ${analysis.recursion_detected ? 'Yes' : 'No'}
                ${analysis.notes && analysis.notes.length ? `<div class="analysis-notes">Notes: ${analysis.notes.join('; ')}</div>` : ''}
            </div>
        `;
        testCases.appendChild(analysisBlock);
    }
    result.results.forEach(testResult => {
        const testCase = document.createElement('div');
        testCase.className = `test-case ${testResult.passed ? 'passed' : 'failed'}`;
        
        testCase.innerHTML = `
            <div class="test-case-header">
                <span class="test-case-title">Test ${testResult.test + 1}: ${testResult.description}</span>
                <span class="test-case-status ${testResult.passed ? 'passed' : 'failed'}">
                    ${testResult.passed ? 'PASS' : 'FAIL'}
                </span>
            </div>
            <div class="test-case-details">
                ${testResult.output}
            </div>
        `;
        
        testCases.appendChild(testCase);
    });
}

function resetCode() {
    if (currentProblem && problems[currentProblem]) {
        codeMirrorInstance.setValue(problems[currentProblem].starter_code);
        document.getElementById('output').textContent = '';
        document.getElementById('testResults').style.display = 'none';
        showMessage('Code reset to starter template. You can start fresh!', 'success');
        console.log('Code reset successfully');
    } else {
        showMessage('Please select a problem first.', 'error');
    }
}

function clearOutput() {
    document.getElementById('output').textContent = '';
}

function showLoading(buttonId) {
    const button = document.getElementById(buttonId);
    const originalText = button.innerHTML;
    button.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Running...';
    button.disabled = true;
    button.dataset.originalText = originalText;
}

function hideLoading(buttonId) {
    const button = document.getElementById(buttonId);
    button.innerHTML = button.dataset.originalText;
    button.disabled = false;
}

function showMessage(message, type = 'info') {
    const existingMessages = document.querySelectorAll('.message');
    existingMessages.forEach(msg => msg.remove());
    
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}`;
    messageDiv.textContent = message;
    
    const editorArea = document.querySelector('.editor-area');
    editorArea.insertBefore(messageDiv, editorArea.firstChild);
    
    setTimeout(() => {
        messageDiv.remove();
    }, 5000);
}

function saveProgress() {
    localStorage.setItem('pythonCompilerProgress', JSON.stringify(Array.from(completedProblems)));
}

function loadProgress() {
    const saved = localStorage.getItem('pythonCompilerProgress');
    if (saved) {
        completedProblems = new Set(JSON.parse(saved));
    }
    updateProgress();
}

function updateProgress() {
    const completed = completedProblems.size;
    const total = Object.keys(problems).length;
    document.getElementById('completedProblems').textContent = completed;
    document.getElementById('totalProblems').textContent = total;
    const progressFill = document.getElementById('progressFill');
    if (total > 0) {
        progressFill.style.width = `${(completed / total) * 100}%`;
    }
}

function closeModal() {
    document.getElementById('progressModal').style.display = 'none';
}

function updateExamCompleteUI() {
    // Update security indicator to show exam is complete
    const indicator = document.getElementById('securityIndicator');
    if (indicator) {
        indicator.classList.remove('monitoring-active', 'secure');
        indicator.classList.add('exam-complete');
        indicator.innerHTML = '<i class="fas fa-check-circle"></i> Exam Complete - Monitoring Stopped';
    }
    
    // Disable all editor controls
    const editorControls = ['runCode', 'testCode', 'resetCode'];
    editorControls.forEach(id => {
        const btn = document.getElementById(id);
        if (btn) {
            btn.disabled = true;
            btn.style.opacity = '0.5';
        }
    });
    
    // Make code editor read-only
    if (codeMirrorInstance) {
        codeMirrorInstance.setOption('readOnly', true);
    }
    
    // Update problem list to show exam is over
    const problemList = document.getElementById('problemList');
    if (problemList) {
        problemList.innerHTML = '<p style="color: #28a745; text-align: center; font-weight: bold;">✅ Exam Complete! All monitoring stopped.</p>';
    }
    
    // Remove timer if it exists
    const timerElement = document.getElementById('testTimer');
    if (timerElement) {
        timerElement.remove();
    }
    
    // Show final message
    showMessage('🎉 Exam completed! Video and audio monitoring has been stopped. Your performance report has been generated.', 'success');
    
    console.log('Exam UI updated - all monitoring stopped and controls disabled');
}

async function autoSubmitOnExpiry() {
    // Submit current code once when timer hits zero
    try {
        console.log('Exam time expired - starting auto-submit process...');
        showMessage('Exam time expired! Auto-submitting your work...', 'info');
        
        // First, stop monitoring immediately when time expires
        console.log('Stopping video and audio monitoring...');
        await stopMonitoring();
        
        // Submit current code if there's any
        if (codeMirrorInstance) {
            const code = codeMirrorInstance.getValue();
            if (code && code.trim()) {
                const hasProblem = !!currentProblem;
                const endpoint = hasProblem ? '/api/execute' : '/api/run';
                const payload = hasProblem ? { code, problem_id: currentProblem } : { code };
                
                try {
                    const resp = await fetch(endpoint, {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify(payload)
                    });
                    const result = await resp.json();
                    if (hasProblem) {
                        displayTestResults(result);
                    } else {
                        displayOutput(result);
                    }
                    showMessage('Code auto-submitted successfully.', 'success');
                } catch (submitError) {
                    console.error('Code submission failed:', submitError);
                    showMessage('Code submission failed, but monitoring stopped.', 'warning');
                }
            } else {
                showMessage('No code to submit, but monitoring stopped.', 'info');
            }
        }
        
        // Generate performance report
        console.log('Generating performance report...');
        await generatePerformanceReport();
        
        // Update UI to show exam is over
        updateExamCompleteUI();
        
    } catch (err) {
        console.error('Auto-submit process failed:', err);
        showMessage('Auto-submit process failed, but monitoring stopped.', 'error');
        
        // Even if auto-submit fails, ensure monitoring is stopped
        try {
            await stopMonitoring();
        } catch (stopError) {
            console.error('Failed to stop monitoring:', stopError);
        }
    }
}

async function generatePerformanceReport() {
    try {
        // Collect exam data
        const examData = {
            completed_problems: completedProblems.size,
            warnings: warnings,
            test_results: {}, // Could be enhanced to collect actual test results
            avg_complexity: 'O(1)' // Could be enhanced to calculate from actual submissions
        };
        
        showMessage('Generating performance report...', 'info');
        
        const response = await fetch('/api/exam_complete', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(examData)
        });
        
        const result = await response.json();
        
        if (result.success) {
            showMessage('Performance report generated and sent!', 'success');
            console.log('Performance Analysis:', result.analysis);
        } else {
            showMessage('Failed to generate performance report.', 'error');
        }
        
    } catch (error) {
        console.error('Error generating performance report:', error);
        showMessage('Error generating performance report.', 'error');
    }
}