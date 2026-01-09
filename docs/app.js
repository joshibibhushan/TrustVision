// TrustVision Study Frontend
// API Configuration
// Detect if running locally (localhost, 127.0.0.1, or file:// protocol)
const isLocal = window.location.hostname === 'localhost' || 
                window.location.hostname === '127.0.0.1' ||
                window.location.hostname === '' ||
                window.location.protocol === 'file:';

const API_BASE_URL = isLocal 
    ? 'http://localhost:8000/api'
    : 'https://your-api-url.com/api'; // Update for production

// Application State
let state = {
    participantId: null,
    condition: null,
    currentTrial: null,
    trialNumber: 0,
    startTime: null,
    labels: []
};

// DOM Elements
const startScreen = document.getElementById('start-screen');
const studyScreen = document.getElementById('study-screen');
const completeScreen = document.getElementById('complete-screen');
const startBtn = document.getElementById('start-btn');
const submitBtn = document.getElementById('submit-btn');
const studyImage = document.getElementById('study-image');
const modelOutput = document.getElementById('model-output');
const trialNumber = document.getElementById('trial-number');
const conditionBadge = document.getElementById('condition-badge');
const userLabelSelect = document.getElementById('user-label');
const assistantMessages = document.getElementById('assistant-messages');
const assistantInput = document.getElementById('assistant-input');
const sendAssistantBtn = document.getElementById('send-assistant');
const toggleAssistantBtn = document.getElementById('toggle-assistant');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    startBtn.addEventListener('click', startSession);
    submitBtn.addEventListener('click', submitResponse);
    sendAssistantBtn.addEventListener('click', sendAssistantMessage);
    assistantInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') sendAssistantMessage();
    });
    toggleAssistantBtn.addEventListener('click', toggleAssistant);
});

// Start Session
async function startSession() {
    try {
        const response = await fetch(`${API_BASE_URL}/start_session`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' }
        });
        const data = await response.json();
        
        state.participantId = data.participant_id;
        state.condition = data.condition;
        conditionBadge.textContent = `Condition ${state.condition}`;
        
        // Load labels for dropdown
        await loadLabels();
        
        // Show study screen and load first trial
        showScreen('study');
        await loadTrial();
    } catch (error) {
        console.error('Error starting session:', error);
        alert('Failed to start session. Please try again.');
    }
}

// Load Labels
async function loadLabels() {
    try {
        const response = await fetch(`${API_BASE_URL}/labels`);
        const data = await response.json();
        state.labels = data.labels || [];
        
        // Populate dropdown
        userLabelSelect.innerHTML = '<option value="">Unsure</option>';
        state.labels.forEach(label => {
            const option = document.createElement('option');
            option.value = label;
            option.textContent = label;
            userLabelSelect.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading labels:', error);
    }
}

// Load Trial
async function loadTrial() {
    try {
        const response = await fetch(`${API_BASE_URL}/trial?participant_id=${state.participantId}`);
        const data = await response.json();
        
        if (!data.trial_id) {
            // No more trials
            showScreen('complete');
            return;
        }
        
        state.currentTrial = data;
        state.trialNumber++;
        state.startTime = Date.now();
        
        // Update UI
        trialNumber.textContent = state.trialNumber;
        studyImage.src = `${API_BASE_URL.replace('/api', '')}${data.image_url}`;
        
        // Display model output based on condition
        displayModelOutput(data.model_output, data.condition);
        
        // Reset form
        resetForm();
    } catch (error) {
        console.error('Error loading trial:', error);
        alert('Failed to load trial. Please try again.');
    }
}

// Display Model Output
function displayModelOutput(modelOutput, condition) {
    const outputDiv = document.getElementById('model-output');
    outputDiv.innerHTML = '';
    
    const labelDiv = document.createElement('div');
    labelDiv.className = 'model-label';
    labelDiv.innerHTML = `<strong>Prediction:</strong> ${modelOutput.label}`;
    outputDiv.appendChild(labelDiv);
    
    if (condition === 'B' || condition === 'C' || condition === 'D') {
        const confidenceDiv = document.createElement('div');
        confidenceDiv.className = 'model-confidence';
        confidenceDiv.innerHTML = `<strong>Confidence:</strong> ${(modelOutput.confidence * 100).toFixed(1)}%`;
        outputDiv.appendChild(confidenceDiv);
    }
    
    if (condition === 'C' || condition === 'D') {
        const topkDiv = document.createElement('div');
        topkDiv.className = 'model-topk';
        topkDiv.innerHTML = '<strong>Top 5 Predictions:</strong><ul>' +
            modelOutput.topk.map(p => `<li>${p.label}: ${(p.confidence * 100).toFixed(1)}%</li>`).join('') +
            '</ul>';
        outputDiv.appendChild(topkDiv);
    }
}

// Submit Response
async function submitResponse() {
    const accept = document.querySelector('input[name="accept"]:checked')?.value;
    const trust = document.querySelector('input[name="trust"]:checked')?.value;
    const userLabel = userLabelSelect.value || null;
    const comment = document.getElementById('comment').value.trim() || null;
    const responseTime = Date.now() - state.startTime;
    
    if (!accept || !trust) {
        alert('Please answer all required questions.');
        return;
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}/response`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                participant_id: state.participantId,
                trial_id: state.currentTrial.trial_id,
                accepted: accept === 'true',
                trust_rating: parseInt(trust),
                user_label: userLabel,
                comment: comment,
                response_time_ms: responseTime
            })
        });
        
        const data = await response.json();
        if (data.ok) {
            // Load next trial
            await loadTrial();
        } else {
            alert('Failed to submit response. Please try again.');
        }
    } catch (error) {
        console.error('Error submitting response:', error);
        alert('Failed to submit response. Please try again.');
    }
}

// Reset Form
function resetForm() {
    document.querySelectorAll('input[type="radio"]').forEach(radio => radio.checked = false);
    userLabelSelect.value = '';
    document.getElementById('comment').value = '';
    submitBtn.disabled = true;
    
    // Enable submit when required fields are filled
    document.querySelectorAll('input[type="radio"]').forEach(radio => {
        radio.addEventListener('change', () => {
            const accept = document.querySelector('input[name="accept"]:checked');
            const trust = document.querySelector('input[name="trust"]:checked');
            submitBtn.disabled = !(accept && trust);
        });
    });
}

// Study Assistant
async function sendAssistantMessage() {
    const message = assistantInput.value.trim();
    if (!message) return;
    
    // Add user message to chat
    addMessage('user', message);
    assistantInput.value = '';
    
    try {
        const response = await fetch(`${API_BASE_URL}/assistant`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                participant_id: state.participantId,
                message: message
            })
        });
        
        const data = await response.json();
        addMessage('assistant', data.answer, data.citations);
    } catch (error) {
        console.error('Error querying assistant:', error);
        addMessage('assistant', 'Sorry, I encountered an error. Please try again.');
    }
}

// Add Message to Chat
function addMessage(role, text, citations = []) {
    const messageDiv = document.createElement('div');
    messageDiv.className = `message message-${role}`;
    
    const textDiv = document.createElement('div');
    textDiv.className = 'message-text';
    textDiv.textContent = text;
    messageDiv.appendChild(textDiv);
    
    if (citations && citations.length > 0) {
        const citationsDiv = document.createElement('div');
        citationsDiv.className = 'citations';
        citationsDiv.innerHTML = '<strong>Sources:</strong> ' +
            citations.map(c => `<span class="citation">${c.source}</span>`).join(', ');
        messageDiv.appendChild(citationsDiv);
    }
    
    assistantMessages.appendChild(messageDiv);
    assistantMessages.scrollTop = assistantMessages.scrollHeight;
}

// Toggle Assistant
function toggleAssistant() {
    const content = document.getElementById('assistant-content');
    const isHidden = content.style.display === 'none';
    content.style.display = isHidden ? 'block' : 'none';
    toggleAssistantBtn.textContent = isHidden ? '−' : '+';
}

// Show Screen
function showScreen(screenName) {
    [startScreen, studyScreen, completeScreen].forEach(screen => {
        screen.classList.remove('active');
    });
    
    if (screenName === 'start') startScreen.classList.add('active');
    else if (screenName === 'study') studyScreen.classList.add('active');
    else if (screenName === 'complete') completeScreen.classList.add('active');
}
