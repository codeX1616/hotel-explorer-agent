const micBtn = document.getElementById('micBtn');
const statusText = document.getElementById('statusText');
const chatTranscript = document.getElementById('chatTranscript');
const loader = document.getElementById('loader');
const resultsHeader = document.getElementById('resultsHeader');
const resultsGrid = document.getElementById('resultsGrid');
const sortSelect = document.getElementById('sortSelect');

let isListening = false;
let recognition = null;

// Initialize Speech Recognition
if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    recognition = new SpeechRecognition();
    recognition.continuous = false;
    recognition.interimResults = false;
    recognition.lang = 'en-US';

    recognition.onstart = () => {
        isListening = true;
        micBtn.classList.add('listening');
        statusText.textContent = 'Listening...';
    };

    recognition.onresult = async (event) => {
        const text = event.results[0][0].transcript;
        statusText.textContent = 'Processing...';
        addChatBubble(text, 'user');
        await sendToServer(text);
    };

    recognition.onerror = (event) => {
        console.error('Speech recognition error', event.error);
        statusText.textContent = 'Error: ' + event.error;
        stopListening();
    };

    recognition.onend = () => {
        stopListening();
        if (statusText.textContent === 'Listening...') {
            statusText.textContent = 'Click the mic to speak';
        }
    };
} else {
    statusText.textContent = 'Speech Recognition API not supported in this browser.';
    micBtn.disabled = true;
}

micBtn.addEventListener('click', () => {
    if (isListening) {
        recognition.stop();
    } else {
        recognition.start();
    }
});

function stopListening() {
    isListening = false;
    micBtn.classList.remove('listening');
}

function addChatBubble(text, sender) {
    const bubble = document.createElement('div');
    bubble.className = `chat-bubble ${sender}`;
    bubble.textContent = text;
    chatTranscript.appendChild(bubble);
    chatTranscript.scrollTop = chatTranscript.scrollHeight;
}

function speakText(text) {
    if ('speechSynthesis' in window) {
        const utterance = new SpeechSynthesisUtterance(text);
        utterance.rate = 1.0;
        utterance.pitch = 1.0;
        window.speechSynthesis.speak(utterance);
    }
}

async function sendToServer(text) {
    try {
        const response = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message: text })
        });
        
        const data = await response.json();
        const replyText = data.response;
        
        addChatBubble(replyText, 'agent');
        speakText(replyText);
        statusText.textContent = 'Click the mic to reply';

        if (data.should_search) {
            triggerSearch();
        }
    } catch (error) {
        console.error('Error sending message to server:', error);
        statusText.textContent = 'Error connecting to server.';
    }
}

async function triggerSearch() {
    // Show loader
    loader.style.display = 'flex';
    resultsHeader.style.display = 'none';
    resultsGrid.style.display = 'none';
    resultsGrid.innerHTML = '';

    try {
        const sortBy = sortSelect.value;
        const response = await fetch(`/api/search?sort_by=${sortBy}`);
        const hotels = await response.json();
        
        loader.style.display = 'none';
        renderResults(hotels);
    } catch (error) {
        console.error('Search error:', error);
        loader.style.display = 'none';
        statusText.textContent = 'Search failed.';
    }
}

function renderResults(hotels) {
    resultsHeader.style.display = 'flex';
    resultsGrid.style.display = 'grid';
    
    hotels.forEach((hotel, index) => {
        const card = document.createElement('div');
        card.className = 'hotel-card';
        card.style.animationDelay = `${index * 0.1}s`;
        
        card.innerHTML = `
            <img src="${hotel.image_url}" alt="${hotel.name}" class="hotel-img">
            <div class="hotel-info">
                <div class="hotel-header">
                    <h3 class="hotel-name">${hotel.name}</h3>
                    <div class="hotel-price">$${hotel.price}</div>
                </div>
                <div class="hotel-meta">
                    <div class="meta-item">⭐ ${hotel.rating} (${hotel.reviews_count} reviews)</div>
                    <div class="meta-item">📍 ${hotel.distance_from_center} from center</div>
                    <div class="meta-item">🌐 Found on ${hotel.source}</div>
                </div>
                <button class="book-btn" onclick="window.open('${hotel.url}', '_blank')">View Deal</button>
            </div>
        `;
        resultsGrid.appendChild(card);
    });
}

sortSelect.addEventListener('change', () => {
    triggerSearch();
});
