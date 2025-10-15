// anti_cheating.js
// Debugging: Verify script is loaded
console.log('Anti-cheating script loaded successfully');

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

// Fetch user role from server
async function fetchUserRole() {
    try {
        const response = await fetch('/api/user_role');
        const data = await response.json();
        userRole = data.role;
        console.log(`User role fetched: ${userRole}`);
    } catch (error) {
        console.error('Error fetching user role:', error);
        showMessage('Error fetching user role. Assuming candidate mode.', 'error');
        userRole = 'candidate';
    }
}

// Start 5-minute question timer
function startQuestionTimer() {
    if (userRole !== 'candidate') {
        console.log('Question timer disabled for non-candidate role');
        return;
    }
    const fiveMinutes = 5 * 60 * 1000; // 5 minutes in milliseconds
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

// Start 5-minute overall test timer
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
            blockAllTests();
        }
    }, 1000);
}

async function blockAllTests() {
    // First, stop and save the recordings
    console.log('Exam timer expired - stopping and saving recordings...');
    
    try {
        // Call the API to stop monitoring and save recordings
        const response = await fetch('/api/stop_monitoring', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            }
        });
        
        if (response.ok) {
            const data = await response.json();
            console.log('Recordings saved successfully:', data);
            
            // Show success message about recordings
            if (data.video_file || data.audio_file) {
                showMessage('Exam time expired! Recordings have been saved successfully.', 'info');
            }
        } else {
            console.error('Failed to stop monitoring:', response.statusText);
            showMessage('Exam time expired! Warning: Recordings may not have been saved properly.', 'warning');
        }
    } catch (error) {
        console.error('Error stopping monitoring:', error);
        showMessage('Exam time expired! Error saving recordings.', 'error');
    }
    
    // Then block the UI
    const problemList = document.getElementById('problemList');
    if (problemList) {
        problemList.innerHTML = '<p style="color: red; text-align: center;">Testing time is over! All tests are now blocked. Your recordings have been saved.</p>';
    }
    
    // Show final message
    setTimeout(() => {
        showMessage('Testing time is over! All tests are now blocked. Your exam recordings have been saved.', 'error');
    }, 1000);
    
    const timerElement = document.getElementById('testTimer');
    if (timerElement) {
        timerElement.remove();
    }
    
    // Optionally, trigger exam analysis after a delay
    setTimeout(() => {
        triggerExamAnalysis();
    }, 2000);
}

// Function to trigger exam analysis
async function triggerExamAnalysis() {
    try {
        const response = await fetch('/api/analyze_exam', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                completed_problems: completedProblems || 0,
                warnings: warnings || 0,
                snapshots_taken: 0 || 0,
                tab_switches: 0 || 0
            })
        });
        
        if (response.ok) {
            const data = await response.json();
            console.log('Exam analysis triggered:', data);
        }
    } catch (error) {
        console.error('Error triggering exam analysis:', error);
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
        <button id="pauseTimer">Pause Timer</button>
        <button id="resetTimer">Reset Timer</button>
    `;
    document.body.appendChild(controlsDiv);

    document.getElementById('pauseTimer').addEventListener('click', () => {
        if (overallTestTimer) {
            clearInterval(overallTestTimer);
            showMessage('Overall timer paused.', 'info');
        }
        if (questionTimer) {
            clearTimeout(questionTimer);
            showMessage('Question timer paused.', 'info');
        }
    });

    document.getElementById('resetTimer').addEventListener('click', () => {
        remainingTime = 30 * 60;
        startOverallTestTimer();
        startQuestionTimer();
        showMessage('Timers reset.', 'info');
    });
}

function blockCopyPaste() {
    if (userRole !== 'candidate') {
        console.log('Copy-paste blocking disabled for non-candidate role');
        return;
    }
    console.log('Setting up copy-paste blocking...');
    const codeEditorElement = document.getElementById('codeEditor');
    let editorContent = codeMirrorInstance.getValue();

    codeEditorElement.addEventListener('copy', (e) => {
        console.log('Copy action detected');
        e.clipboardData.setData('text/plain', codeMirrorInstance.getSelection());
        e.preventDefault();
        showMessage('Code copied within editor.', 'info');
    });

    codeEditorElement.addEventListener('cut', (e) => {
        console.log('Cut action detected');
        e.preventDefault();
        showMessage('Cutting is not allowed!', 'error');
        takeSnapshot('copy_paste', 'Cut action detected');
    });

    codeEditorElement.addEventListener('paste', (e) => {
        console.log('Paste action detected');
        const pastedContent = e.clipboardData.getData('text');
        if (pastedContent && !editorContent.includes(pastedContent)) {
            e.preventDefault();
            showMessage('Pasting external content is not allowed!', 'error');
            takeSnapshot('copy_paste', 'Paste external content detected', pastedContent);
        } else {
            showMessage('Pasting within editor allowed.', 'info');
        }
    });

    codeMirrorInstance.on('change', () => {
        editorContent = codeMirrorInstance.getValue();
    });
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
                takeSnapshot('tab_switch', 'Tab switch detected after grace period');
                if (warnings >= maxWarnings) {
                    blockUserTemporarily();
                }
            }, 2000);
        } else {
            clearTimeout(tabSwitchTimeout);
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

function takeSnapshot(folder, reason, clipboardContent = null) {
    if (userRole !== 'candidate') return;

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
        }),
    }).catch((error) => {
        console.error('Error taking snapshot:', error);
    });
}

function blockUserTemporarily() {
    isBlocked = true;
    showMessage('You are temporarily blocked for 30 seconds due to multiple warnings.', 'error');
    setTimeout(() => {
        isBlocked = false;
        warnings = 0;
        showMessage('You can continue now.', 'success');
    }, 30000);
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

// Ensure CodeMirror is initialized only once
let codeMirrorInstance;
document.addEventListener('DOMContentLoaded', function() {
    const codeEditorElement = document.getElementById('codeEditor');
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
});

async function loadProblems() {
    try {
        const response = await fetch('/api/problems');
        problems = await response.json();
        renderProblemList();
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
}

function setupEventListeners() {
    document.getElementById('runCode').addEventListener('click', runCode);
    document.getElementById('testCode').addEventListener('click', testCode);
    document.getElementById('resetCode').addEventListener('click', resetCode);
    document.getElementById('clearOutput').addEventListener('click', clearOutput);
    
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
    
    testResults.style.display = 'block';
    
    testSummary.innerHTML = `
        <span style="color: ${result.passed_tests === result.total_tests ? '#28a745' : '#dc3545'}">
            ${result.passed_tests}/${result.total_tests} tests passed
        </span>
    `;
    
    testCases.innerHTML = '';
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
    button.innerHTML = '<span class="loading"></span> Running...';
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
}

function checkBlockingState() {
    // Implement if needed
}

function setupRefreshDetection() {
    // Already handled in blockRefresh
}

document.addEventListener('DOMContentLoaded', async function() {
    await fetchUserRole();
    loadProblems();
    setupEventListeners();
    loadProgress();
    checkBlockingState();
    setupRefreshDetection();
    if (userRole === 'candidate') {
        initializeAntiCheating();
    } else {
        console.log('Anti-cheating disabled for role:', userRole);
        showMessage('Anti-cheating features disabled.', 'info');
    }
    startQuestionTimer();
    startOverallTestTimer();
    setupAdminTimerControls();
});