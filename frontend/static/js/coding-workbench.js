/**
 * FRIDAY Coding Workbench & Screen Vision Dashboard Controller
 */

function initCodingWorkbench() {
    const btnRefactor = document.getElementById('btnRefactorFile');
    const btnAutoDebug = document.getElementById('btnAutoDebug');
    const targetFileInput = document.getElementById('codingTargetFile');
    const instructionInput = document.getElementById('codingInstruction');
    const consoleOutput = document.getElementById('codingConsoleOutput');

    if (btnRefactor) {
        btnRefactor.addEventListener('click', async () => {
            const filePath = targetFileInput?.value.trim();
            const instruction = instructionInput?.value.trim();

            if (!filePath || !instruction) {
                showToast('Please provide both target file and instructions.', 'error', 'Validation');
                return;
            }

            btnRefactor.disabled = true;
            btnRefactor.textContent = '⏳ Refactoring...';
            if (consoleOutput) {
                consoleOutput.textContent = `[Coding Agent] Refactoring '${filePath}'...\nInstruction: ${instruction}\nWaiting for LLM generation...`;
            }

            try {
                const res = await fetch(`${CONFIG.apiBase}/code/refactor`, {
                    method: 'POST',
                    headers: apiJsonHeaders(),
                    body: JSON.stringify({ file_path: filePath, instruction: instruction })
                });
                const data = await res.json();

                if (data.success) {
                    showToast(data.message || 'File refactored successfully!', 'success', 'Refactor Complete');
                    if (consoleOutput) {
                        consoleOutput.textContent = `[SUCCESS] ${data.message}\nBytes written: ${data.bytes_written || 'N/A'}\nFile: ${data.file_path}`;
                    }
                } else {
                    showToast(data.error || 'Refactoring failed.', 'error', 'Error');
                    if (consoleOutput) {
                        consoleOutput.textContent = `[FAILED] Error: ${data.error}`;
                    }
                }
            } catch (err) {
                console.error('[CodingWorkbench] Error:', err);
                if (consoleOutput) consoleOutput.textContent = `[ERROR] Network or server error: ${err.message}`;
            } finally {
                btnRefactor.disabled = false;
                btnRefactor.textContent = '⚡ Refactor File';
            }
        });
    }

    if (btnAutoDebug) {
        btnAutoDebug.addEventListener('click', async () => {
            const filePath = targetFileInput?.value.trim();
            btnAutoDebug.disabled = true;
            btnAutoDebug.textContent = '⏳ Debugging Tests...';

            if (consoleOutput) {
                consoleOutput.textContent = `[Self-Debug Loop] Starting test-driven debug loop on pytest...\nTarget file: ${filePath || 'Auto-detect'}\nRunning tests...`;
            }

            try {
                const res = await fetch(`${CONFIG.apiBase}/code/auto-debug`, {
                    method: 'POST',
                    headers: apiJsonHeaders(),
                    body: JSON.stringify({ test_command: 'pytest', target_file: filePath || null, max_attempts: 3 })
                });
                const data = await res.json();

                if (data.success) {
                    showToast(data.message || 'All tests passing!', 'success', 'Debug Succeeded');
                    if (consoleOutput) {
                        consoleOutput.textContent = `[SUCCESS] ${data.message}\nAttempts taken: ${data.attempts}\n\nSTDOUT Output:\n${data.stdout || ''}`;
                    }
                } else {
                    showToast(data.error || 'Tests failed.', 'error', 'Debug Incomplete');
                    if (consoleOutput) {
                        consoleOutput.textContent = `[INCOMPLETE] ${data.error}\nAttempts: ${data.attempts}\n\nLast Output:\n${data.last_output || ''}`;
                    }
                }
            } catch (err) {
                console.error('[CodingWorkbench] Error:', err);
                if (consoleOutput) consoleOutput.textContent = `[ERROR] Error: ${err.message}`;
            } finally {
                btnAutoDebug.disabled = false;
                btnAutoDebug.textContent = '🧪 Run Tests & Auto-Fix';
            }
        });
    }
}

function initScreenVision() {
    const btnAnalyze = document.getElementById('btnAnalyzeScreen');
    const promptInput = document.getElementById('visionPromptInput');
    const statusText = document.getElementById('visionStatusText');
    const outputContainer = document.getElementById('visionOutputContainer');

    if (!btnAnalyze) return;

    btnAnalyze.addEventListener('click', async () => {
        const prompt = promptInput?.value.trim() || 'Describe what is on my screen and identify any errors or active windows';

        btnAnalyze.disabled = true;
        btnAnalyze.textContent = '⏳ Capturing & Analyzing...';
        if (statusText) statusText.style.display = 'block';
        if (outputContainer) {
            outputContainer.style.display = 'block';
            outputContainer.textContent = 'Streaming analysis from vision model...';
        }

        try {
            const res = await fetch(`${CONFIG.apiBase}/screen/analyze`, {
                method: 'POST',
                headers: apiJsonHeaders(),
                body: JSON.stringify({ prompt: prompt })
            });
            const data = await res.json();

            if (data.success) {
                showToast('Screen analysis complete!', 'success', 'Vision Complete');
                if (outputContainer) {
                    outputContainer.innerHTML = `<strong>Model (${data.model}):</strong><br/><div style="margin-top: 8px; white-space: pre-wrap;">${escapeHtml(data.analysis)}</div>`;
                }
            } else {
                showToast(data.error || 'Vision analysis failed.', 'error', 'Vision Error');
                if (outputContainer) {
                    outputContainer.textContent = `[FAILED] ${data.error || data.fallback_message || 'Could not analyze screen.'}`;
                }
            }
        } catch (err) {
            console.error('[ScreenVision] Error:', err);
            if (outputContainer) outputContainer.textContent = `[ERROR] ${err.message}`;
        } finally {
            btnAnalyze.disabled = false;
            btnAnalyze.textContent = '👁️ Capture & Analyze Current Screen';
            if (statusText) statusText.style.display = 'none';
        }
    });
}

document.addEventListener('DOMContentLoaded', () => {
    initCodingWorkbench();
    initScreenVision();
});
