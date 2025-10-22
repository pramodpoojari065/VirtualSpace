// Personalized Autocomplete System
class PersonalizedAutocomplete {
    constructor() {
        this.suggestionBoxes = new Map();
        this.currentField = null;
        this.selectedIndex = -1;
        this.init();
    }

    init() {
        // Initialize search bar autocomplete
        this.initSearchBar();

        // Initialize form field autocomplete
        this.initFormFields();

        // Initialize message field autocomplete
        this.initMessageFields();

        // Close suggestion boxes when clicking outside
        document.addEventListener('click', (e) => {
            if (!e.target.closest('.autocomplete-container')) {
                this.closeAllSuggestionBoxes();
            }
        });

        // Global keyboard navigation
        document.addEventListener('keydown', (e) => {
            this.handleGlobalKeydown(e);
        });
    }

    initSearchBar() {
        const searchInput = document.querySelector('input[name="searched"]');
        if (searchInput) {
            this.setupAutocomplete(searchInput, 'search', true); // true for search bar
        }
    }

    initFormFields() {
        // Registration form fields
        const registrationFields = [
            { selector: 'input[name="username"]', type: 'username' },
            { selector: 'input[name="email"]', type: 'email' },
            { selector: 'input[name="phone"]', type: 'phone' },
            { selector: 'input[name="first_name"]', type: 'first_name' },
            { selector: 'input[name="last_name"]', type: 'last_name' },
            { selector: 'input[name="address"]', type: 'address' },
            { selector: 'input[name="city"]', type: 'city' },
            { selector: 'input[name="state"]', type: 'state' },
            { selector: 'input[name="country"]', type: 'country' },
            { selector: 'input[name="pincode"]', type: 'pincode' },
            { selector: 'input[name="current_company"]', type: 'company' },
            { selector: 'input[name="current_position"]', type: 'position' },
            { selector: 'input[name="masters_college"]', type: 'college' },
            { selector: 'input[name="bachelors_college"]', type: 'college' },
            { selector: 'input[name="puc_college"]', type: 'college' },
            { selector: 'input[name="sslc_school"]', type: 'school' }
        ];

        registrationFields.forEach(field => {
            const input = document.querySelector(field.selector);
            if (input) {
                this.setupAutocomplete(input, field.type, false);
            }
        });
    }

    initMessageFields() {
        // Message input fields
        const messageFields = [
            { selector: 'textarea[name="message_content"]', type: 'message' },
            { selector: '#messageContent', type: 'message' },
            { selector: 'input[name="search"]', type: 'user_search' }
        ];

        messageFields.forEach(field => {
            const input = document.querySelector(field.selector);
            if (input) {
                this.setupAutocomplete(input, field.type, false, true); // true for message fields
            }
        });

        // Also handle dynamically created message fields
        this.observeMessageFields();
    }

    observeMessageFields() {
        // Observe for dynamically added message fields
        const observer = new MutationObserver((mutations) => {
            mutations.forEach((mutation) => {
                mutation.addedNodes.forEach((node) => {
                    if (node.nodeType === 1) { // Element node
                        const messageInputs = node.querySelectorAll('textarea[name="message_content"], #messageContent');
                        messageInputs.forEach(input => {
                            if (!this.suggestionBoxes.has(input)) {
                                this.setupAutocomplete(input, 'message', false, true);
                            }
                        });
                    }
                });
            });
        });

        observer.observe(document.body, {
            childList: true,
            subtree: true
        });
    }

    setupAutocomplete(input, fieldType, isSearchBar = false, isMessageField = false) {
        // Create suggestion container
        const container = document.createElement('div');
        container.className = 'autocomplete-container';
        container.style.cssText = `
            position: relative;
            display: inline-block;
            width: 100%;
        `;

        // Insert container after input
        input.parentNode.insertBefore(container, input.nextSibling);
        container.appendChild(input);

        // Create suggestion box with enhanced styling
        const suggestionBox = document.createElement('div');
        suggestionBox.className = 'autocomplete-suggestions';

        if (isSearchBar) {
            suggestionBox.style.cssText = `
                position: absolute;
                top: 100%;
                left: 0;
                right: 0;
                background: white;
                border: 2px solid #007bff;
                border-top: none;
                border-radius: 0 0 8px 8px;
                max-height: 250px;
                overflow-y: auto;
                z-index: 1000;
                display: none;
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                font-family: 'Poppins', sans-serif;
            `;
        } else if (isMessageField) {
            suggestionBox.style.cssText = `
                position: absolute;
                top: 100%;
                left: 0;
                right: 0;
                background: white;
                border: 2px solid #28a745;
                border-top: none;
                border-radius: 0 0 8px 8px;
                max-height: 200px;
                overflow-y: auto;
                z-index: 1000;
                display: none;
                box-shadow: 0 4px 12px rgba(0,0,0,0.15);
                font-family: 'Poppins', sans-serif;
            `;
        } else {
            suggestionBox.style.cssText = `
                position: absolute;
                top: 100%;
                left: 0;
                right: 0;
                background: white;
                border: 1px solid #ddd;
                border-top: none;
                border-radius: 0 0 4px 4px;
                max-height: 200px;
                overflow-y: auto;
                z-index: 1000;
                display: none;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            `;
        }

        container.appendChild(suggestionBox);
        this.suggestionBoxes.set(input, suggestionBox);

        // Add event listeners
        let debounceTimer;
        input.addEventListener('input', (e) => {
            clearTimeout(debounceTimer);
            debounceTimer = setTimeout(() => {
                this.handleInput(e.target, fieldType);
            }, 300);
        });

        input.addEventListener('focus', (e) => {
            this.currentField = e.target;
            if (e.target.value.length > 0) {
                this.handleInput(e.target, fieldType);
            }
        });

        input.addEventListener('blur', (e) => {
            // Delay hiding to allow clicking on suggestions
            setTimeout(() => {
                if (this.currentField !== e.target) {
                    this.hideSuggestions(input);
                }
            }, 200);
        });

        // Enhanced keyboard navigation
        if (isSearchBar || isMessageField) {
            input.addEventListener('keydown', (e) => {
                this.handleEnhancedKeydown(e, input, fieldType);
            });
        }

        // Save input history when form is submitted
        const form = input.closest('form');
        if (form) {
            form.addEventListener('submit', (e) => {
                if (input.value.trim()) {
                    this.saveSearchHistory(input.value.trim(), fieldType);
                }
            });
        }
    }

    handleEnhancedKeydown(e, input, fieldType) {
        const suggestionBox = this.suggestionBoxes.get(input);
        if (!suggestionBox || suggestionBox.style.display === 'none') return;

        const items = suggestionBox.querySelectorAll('.suggestion-item');

        switch (e.key) {
            case 'ArrowDown':
                e.preventDefault();
                this.selectedIndex = Math.min(this.selectedIndex + 1, items.length - 1);
                this.updateSelection(items);
                break;
            case 'ArrowUp':
                e.preventDefault();
                this.selectedIndex = Math.max(this.selectedIndex - 1, -1);
                this.updateSelection(items);
                break;
            case 'Enter':
                e.preventDefault();
                if (this.selectedIndex >= 0 && items[this.selectedIndex]) {
                    input.value = items[this.selectedIndex].textContent;
                    this.hideSuggestions(input);
                    // Trigger form submission for search
                    const form = input.closest('form');
                    if (form) form.submit();
                }
                break;
            case 'Escape':
                this.hideSuggestions(input);
                this.selectedIndex = -1;
                break;
        }
    }

    handleGlobalKeydown(e) {
        if (e.key === 'Escape') {
            this.closeAllSuggestionBoxes();
            this.selectedIndex = -1;
        }
    }

    updateSelection(items) {
        items.forEach((item, index) => {
            if (index === this.selectedIndex) {
                item.style.backgroundColor = '#007bff';
                item.style.color = 'white';
            } else {
                item.style.backgroundColor = 'white';
                item.style.color = '#333';
            }
        });
    }

    async handleInput(input, fieldType) {
        const query = input.value.trim();
        if (query.length < 2) {
            this.hideSuggestions(input);
            return;
        }

        try {
            const response = await fetch(`/userapp/get-autocomplete-suggestions/?field_type=${fieldType}&query=${encodeURIComponent(query)}`);
            const data = await response.json();

            this.showSuggestions(input, data.suggestions, fieldType === 'search', fieldType === 'message');
        } catch (error) {
            console.error('Error fetching suggestions:', error);
        }
    }

    showSuggestions(input, suggestions, isSearchBar = false, isMessageField = false) {
        const suggestionBox = this.suggestionBoxes.get(input);
        if (!suggestionBox) return;

        if (suggestions.length === 0) {
            this.hideSuggestions(input);
            return;
        }

        suggestionBox.innerHTML = '';
        this.selectedIndex = -1;

        // Add header
        if (isSearchBar) {
            const header = document.createElement('div');
            header.className = 'suggestion-header';
            header.textContent = `Recent searches (${suggestions.length})`;
            header.style.cssText = `
                padding: 8px 12px;
                background: #f8f9fa;
                border-bottom: 1px solid #dee2e6;
                font-weight: 600;
                font-size: 12px;
                color: #6c757d;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            `;
            suggestionBox.appendChild(header);
        } else if (isMessageField) {
            const header = document.createElement('div');
            header.className = 'suggestion-header';
            header.textContent = `Recent messages (${suggestions.length})`;
            header.style.cssText = `
                padding: 8px 12px;
                background: #e8f5e8;
                border-bottom: 1px solid #28a745;
                font-weight: 600;
                font-size: 12px;
                color: #28a745;
                text-transform: uppercase;
                letter-spacing: 0.5px;
            `;
            suggestionBox.appendChild(header);
        }

        suggestions.forEach((suggestion, index) => {
            const item = document.createElement('div');
            item.className = 'suggestion-item';

            if (isSearchBar) {
                item.style.cssText = `
                    padding: 12px 16px;
                    cursor: pointer;
                    border-bottom: 1px solid #f1f3f4;
                    font-size: 14px;
                    transition: all 0.2s ease;
                    display: flex;
                    align-items: center;
                `;

                // Add search icon
                const icon = document.createElement('span');
                icon.innerHTML = '🔍';
                icon.style.marginRight = '8px';
                icon.style.fontSize = '12px';
                item.appendChild(icon);

                const text = document.createElement('span');
                text.textContent = suggestion;
                item.appendChild(text);
            } else if (isMessageField) {
                item.style.cssText = `
                    padding: 12px 16px;
                    cursor: pointer;
                    border-bottom: 1px solid #e8f5e8;
                    font-size: 14px;
                    transition: all 0.2s ease;
                    display: flex;
                    align-items: center;
                `;

                // Add message icon
                const icon = document.createElement('span');
                icon.innerHTML = '💬';
                icon.style.marginRight = '8px';
                icon.style.fontSize = '12px';
                item.appendChild(icon);

                const text = document.createElement('span');
                text.textContent = suggestion;
                item.appendChild(text);
            } else {
                item.style.cssText = `
                    padding: 8px 12px;
                    cursor: pointer;
                    border-bottom: 1px solid #eee;
                    font-size: 14px;
                `;
                item.textContent = suggestion;
            }

            item.addEventListener('mouseenter', () => {
                this.selectedIndex = index;
                this.updateSelection(suggestionBox.querySelectorAll('.suggestion-item'));
            });

            item.addEventListener('mouseleave', () => {
                this.selectedIndex = -1;
                this.updateSelection(suggestionBox.querySelectorAll('.suggestion-item'));
            });

            item.addEventListener('click', () => {
                input.value = suggestion;
                this.hideSuggestions(input);
                input.focus();

                // Auto-submit search form
                if (isSearchBar) {
                    const form = input.closest('form');
                    if (form) form.submit();
                }
            });

            suggestionBox.appendChild(item);
        });

        suggestionBox.style.display = 'block';
    }

    hideSuggestions(input) {
        const suggestionBox = this.suggestionBoxes.get(input);
        if (suggestionBox) {
            suggestionBox.style.display = 'none';
        }
        this.selectedIndex = -1;
    }

    closeAllSuggestionBoxes() {
        this.suggestionBoxes.forEach((suggestionBox) => {
            suggestionBox.style.display = 'none';
        });
        this.currentField = null;
        this.selectedIndex = -1;
    }

    async saveSearchHistory(query, fieldType) {
        try {
            const formData = new FormData();
            formData.append('query', query);
            formData.append('field_type', fieldType);
            formData.append('csrfmiddlewaretoken', this.getCSRFToken());

            await fetch('/userapp/save-search-history/', {
                method: 'POST',
                body: formData
            });
        } catch (error) {
            console.error('Error saving search history:', error);
        }
    }

    getCSRFToken() {
        const token = document.querySelector('[name=csrfmiddlewaretoken]');
        return token ? token.value : '';
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new PersonalizedAutocomplete();
}); 