const API_URL = '/api/distill';

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('distill-form');
    const submitBtn = document.getElementById('submit-btn');
    const btnText = submitBtn.querySelector('.btn-text');
    const loader = submitBtn.querySelector('.loader');
    const errorMessage = document.getElementById('error-message');

    // Sections
    const inputSection = document.getElementById('input-section');
    const loadingState = document.getElementById('loading-state');
    const resultsSection = document.getElementById('results-section');
    const clarificationSection = document.getElementById('clarification-section');

    // Reset Buttons
    document.getElementById('new-search-btn').addEventListener('click', resetUI);
    document.getElementById('reset-btn').addEventListener('click', resetUI);

    form.addEventListener('submit', async (e) => {
        e.preventDefault();

        // UI Transition: Input -> Loading
        setLoading(true);
        errorMessage.classList.add('hidden');
        inputSection.classList.add('hidden');
        loadingState.classList.remove('hidden');
        resultsSection.classList.add('hidden');
        clarificationSection.classList.add('hidden');

        // Collect Data
        const formData = {
            name: document.getElementById('name').value,
            role: document.getElementById('role').value,
            description: document.getElementById('description').value,
            profile_links: document.getElementById('links').value
        };

        try {
            const response = await fetch(API_URL, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(formData)
            });

            const data = await response.json();

            if (!response.ok) {
                throw new Error(data.detail || 'Failed to distill persona');
            }

            loadingState.classList.add('hidden');

            if (data.status === 'success') {
                renderPersona(data.persona);
                resultsSection.classList.remove('hidden');
            } else if (data.status === 'ambiguous') {
                renderClarification(data.clarification);
                clarificationSection.classList.remove('hidden');
            } else {
                showError(data.message || 'Unknown state');
                inputSection.classList.remove('hidden');
            }

        } catch (error) {
            console.error(error);
            loadingState.classList.add('hidden');
            inputSection.classList.remove('hidden');
            showError(error.message);
        } finally {
            setLoading(false);
        }
    });

    function setLoading(isLoading) {
        submitBtn.disabled = isLoading;
        if (isLoading) {
            btnText.classList.add('hidden');
            loader.classList.remove('hidden');
        } else {
            btnText.classList.remove('hidden');
            loader.classList.add('hidden');
        }
    }

    function showError(msg) {
        errorMessage.textContent = msg;
        errorMessage.classList.remove('hidden');
    }

    function resetUI() {
        resultsSection.classList.add('hidden');
        clarificationSection.classList.add('hidden');
        inputSection.classList.remove('hidden');
        form.reset();
    }

    function renderClarification(clarification) {
        const container = document.getElementById('clarification-content');
        container.innerHTML = '';

        if (clarification.questions) {
            const list = document.createElement('ul');
            list.className = 'simple-list';
            clarification.questions.forEach(q => {
                const li = document.createElement('li');
                li.textContent = q;
                list.appendChild(li);
            });
            container.appendChild(list);
        }

        if (clarification.suggestions) {
            const p = document.createElement('p');
            p.className = 'mt-20';
            p.style.color = 'var(--text-secondary)';
            p.textContent = "Suggestions: " + clarification.suggestions.join(', ');
            container.appendChild(p);
        }
    }

    function renderPersona(persona) {
        // Summary & Confidence
        document.getElementById('persona-summary').textContent = persona.summary;
        const confPercent = Math.round(persona.global_confidence * 100);
        const confEl = document.getElementById('global-confidence');
        confEl.textContent = `${confPercent}%`;
        confEl.style.color = confPercent > 80 ? 'var(--success-color)' :
            confPercent > 50 ? 'var(--warning-color)' : 'var(--error-color)';

        // Traits
        const traitsContainer = document.getElementById('traits-list');
        traitsContainer.innerHTML = '';

        Object.entries(persona.traits).forEach(([name, trait]) => {
            const percentage = Math.round(trait.score * 100);

            const div = document.createElement('div');
            div.className = 'trait-item';
            div.innerHTML = `
                <div class="trait-header">
                    <strong>${name}</strong>
                    <span class="trait-score">${percentage}%</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: ${percentage}%"></div>
                </div>
            `;
            traitsContainer.appendChild(div);
        });

        // Insights
        document.getElementById('comm-style').textContent = persona.communication_style || 'Not identified';

        renderList('likes-list', persona.likes);
        renderList('dislikes-list', persona.dislikes);
        renderList('followup-list', persona.follow_up_requests);
    }

    function renderList(elementId, items) {
        const list = document.getElementById(elementId);
        list.innerHTML = '';
        if (items && items.length > 0) {
            items.forEach(item => {
                const li = document.createElement('li');
                li.textContent = item;
                list.appendChild(li);
            });
        } else {
            const li = document.createElement('li');
            li.textContent = 'None identified';
            li.style.color = 'var(--text-secondary)';
            li.style.listStyle = 'none';
            list.appendChild(li);
        }
    }
});
