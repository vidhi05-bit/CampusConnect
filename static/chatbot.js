(() => {
  const form = document.getElementById('chat-form');
  const input = document.getElementById('message');
  const messages = document.getElementById('messages');
  const clearButton = document.getElementById('clear');
  const welcome = document.getElementById('welcome-message');
  const sendButton = form ? form.querySelector('button[type="submit"]') : null;
  if (!form || !input || !messages) return;

  let waiting = false;

  function scrollToLatest() {
    const panel = document.querySelector('.chat-content');
    if (panel) panel.scrollTo({ top: panel.scrollHeight, behavior: 'smooth' });
  }

  function addMessage(text, who, extraClass = '') {
    const bubble = document.createElement('div');
    bubble.className = `bubble ${who} ${extraClass}`.trim();
    bubble.textContent = String(text);
    messages.appendChild(bubble);
    scrollToLatest();
    return bubble;
  }

  async function ask(rawMessage) {
    const message = String(rawMessage || '').trim();
    if (!message || waiting) return;

    if (welcome) welcome.hidden = true;
    addMessage(message, 'user');
    const typing = addMessage('Preparing an answer…', 'bot', 'typing');
    waiting = true;
    if (sendButton) sendButton.disabled = true;

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message })
      });
      const data = await response.json();
      if (!response.ok) {
        typing.textContent = data.error || 'Sorry, your question could not be sent. Please try again.';
        typing.classList.add('error');
      } else {
        typing.textContent = data.answer || 'I could not find an answer. Please contact the institute for assistance.';
        typing.classList.remove('typing');
      }
    } catch (error) {
      typing.textContent = 'Unable to connect right now. Please check your internet connection and try again.';
      typing.classList.remove('typing');
      typing.classList.add('error');
    } finally {
      waiting = false;
      if (sendButton) sendButton.disabled = false;
      input.focus();
      scrollToLatest();
    }
  }

  form.addEventListener('submit', (event) => {
    event.preventDefault();
    const value = input.value.trim();
    if (!value || waiting) return;
    input.value = '';
    ask(value);
  });

  document.querySelectorAll('[data-question]').forEach((button) => {
    button.addEventListener('click', () => {
      const question = button.getAttribute('data-question');
      if (question) ask(question);
    });
  });

  if (clearButton) {
    clearButton.addEventListener('click', async () => {
      if (waiting) return;
      clearButton.disabled = true;
      try {
        const response = await fetch('/api/clear', { method: 'POST' });
        if (!response.ok) throw new Error('Clear request failed');
        messages.replaceChildren();
        if (welcome) welcome.hidden = false;
        input.value = '';
      } catch (error) {
        addMessage('Could not clear the conversation. Please try again.', 'bot', 'error');
      } finally {
        clearButton.disabled = false;
      }
    });
  }
})();
