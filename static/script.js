// Interactive Code Helper - JavaScript

// Example code snippets
const codeExamples = {
    python: {
        fibonacci: `def fibonacci(n):
    """Calculate the nth Fibonacci number using recursion."""
    if n <= 1:
        return n
    return fibonacci(n-1) + fibonacci(n-2)

# Test the function
for i in range(10):
    print(f"F({i}) = {fibonacci(i)}")`,

        class: `class BankAccount:
    """A simple bank account class."""

    def __init__(self, account_holder, initial_balance=0):
        self.account_holder = account_holder
        self.balance = initial_balance
        self.transaction_history = []

    def deposit(self, amount):
        if amount > 0:
            self.balance += amount
            self.transaction_history.append(f"Deposited $" + str(amount))
            return True
        return False

    def withdraw(self, amount):
        if 0 < amount <= self.balance:
            self.balance -= amount
            self.transaction_history.append(f"Withdrew $" + str(amount))
            return True
        return False

    def get_balance(self):
        return self.balance

# Example usage
account = BankAccount("John Doe", 1000)
account.deposit(500)
account.withdraw(200)
print(f"Balance: $" + str(account.get_balance()))`
    },

    javascript: {
        sorting: `// Bubble sort implementation with optimization
function bubbleSort(arr) {
    const n = arr.length;
    let swapped;

    for (let i = 0; i < n - 1; i++) {
        swapped = false;

        // Last i elements are already sorted
        for (let j = 0; j < n - i - 1; j++) {
            if (arr[j] > arr[j + 1]) {
                // Swap elements
                [arr[j], arr[j + 1]] = [arr[j + 1], arr[j]];
                swapped = true;
            }
        }

        // If no swapping occurred, array is sorted
        if (!swapped) break;
    }

    return arr;
}

// Test the function
const numbers = [64, 34, 25, 12, 22, 11, 90];
console.log("Original array:", numbers);
console.log("Sorted array:", bubbleSort([...numbers]));`
    }
};

// DOM elements
let codeForm, codeTextarea, languageSelect, analysisTypeSelect, analyzeBtn, loadingModal;

function hideLoadingModal() {
    console.log('Hiding loading modal after receiving server response...');

    // Hide the Bootstrap modal
    if (loadingModal && typeof loadingModal.hide === 'function') {
        try {
            loadingModal.hide();
        } catch (e) {
            console.log('Modal hide method failed:', e);
        }
    }

    // Also manually hide modal element
    const modalElement = document.getElementById('loadingModal');
    if (modalElement) {
        modalElement.style.display = 'none';
        modalElement.classList.remove('show');
        modalElement.setAttribute('aria-hidden', 'true');
    }

    // Remove any modal backdrops
    document.querySelectorAll('.modal-backdrop').forEach(el => {
        el.remove();
    });

    // Reset body state
    document.body.classList.remove('modal-open');
    document.body.style.overflow = '';
    document.body.style.paddingRight = '';

    console.log('Loading modal hidden successfully');
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeElements();
    setupEventListeners();
    setupFormValidation();
});

function initializeElements() {
    codeForm = document.getElementById('codeForm');
    codeTextarea = document.getElementById('code');
    languageSelect = document.getElementById('language');
    analysisTypeSelect = document.getElementById('analysis_type');
    analyzeBtn = document.getElementById('analyzeBtn');
    loadingModal = new bootstrap.Modal(document.getElementById('loadingModal'));
}

function setupEventListeners() {
    // Form submission
    if (codeForm) {
        codeForm.addEventListener('submit', handleFormSubmit);
    }

    // Language change
    if (languageSelect) {
        languageSelect.addEventListener('change', updatePlaceholder);
    }

    // Analysis type change
    if (analysisTypeSelect) {
        analysisTypeSelect.addEventListener('change', updateAnalysisDescription);
    }

    // Code textarea enhancements
    if (codeTextarea) {
        codeTextarea.addEventListener('keydown', handleCodeInput);
        codeTextarea.addEventListener('input', validateCode);
    }

    // Clear code button
    const clearCodeBtn = document.getElementById('clearCodeBtn');
    if (clearCodeBtn) {
        clearCodeBtn.addEventListener('click', clearCode);
    }
}

function setupFormValidation() {
    // Real-time validation
    const form = document.getElementById('codeForm');
    if (form) {
        form.addEventListener('input', validateForm);
    }
}

function handleFormSubmit(event) {
    event.preventDefault(); // Prevent normal form submission

    if (!validateForm()) {
        return;
    }

    console.log('Starting AJAX form submission...');

    // Show loading modal - will stay visible until we get response
    showLoading();

    // Submit form via AJAX
    const formData = new FormData(codeForm);

    console.log('Sending request to /analyze...');

    fetch('/analyze', {
        method: 'POST',
        body: formData
    })
    .then(response => {
        console.log('Received response from /analyze:', response.status);

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        return response.text();
    })
    .then(html => {
        console.log('Analysis complete! Received HTML response');
        console.log('Response length:', html.length);

        // NOW we can hide the loading modal since we have the response
        hideLoadingModal();

        // Replace the entire page with the new content
        document.open();
        document.write(html);
        document.close();

        console.log('Page content replaced with analysis results');

        // IMPORTANT: Reinitialize event listeners after page content replacement
        setTimeout(() => {
            console.log('Reinitializing event listeners after page replacement...');
            initializeElements();
            setupEventListeners();
            setupFormValidation();

            // Trigger syntax highlighting if available
            if (typeof Prism !== 'undefined') {
                Prism.highlightAll();
            }

            console.log('Event listeners reinitialized - clear button should work now');
        }, 100);
    })
    .catch(error => {
        console.error('Error during analysis:', error);
        hideLoadingModal();
        showError('Failed to analyze code. Please try again.');
    });
}



// Utility functions
function validateForm() {
    const language = languageSelect?.value;
    const analysisType = analysisTypeSelect?.value;
    const code = codeTextarea?.value?.trim();

    let isValid = true;

    // Clear previous validation states
    clearValidationStates();

    // Validate language
    if (!language) {
        setFieldError(languageSelect, 'Please select a programming language');
        isValid = false;
    }

    // Validate analysis type
    if (!analysisType) {
        setFieldError(analysisTypeSelect, 'Please select an analysis type');
        isValid = false;
    }

    // Validate code
    if (!code) {
        setFieldError(codeTextarea, 'Please enter some code to analyze');
        isValid = false;
    } else if (code.length < 10) {
        setFieldError(codeTextarea, 'Code seems too short for meaningful analysis');
        isValid = false;
    }

    // Update button state
    if (analyzeBtn) {
        analyzeBtn.disabled = !isValid;
    }

    return isValid;
}

function clearValidationStates() {
    const fields = [languageSelect, analysisTypeSelect, codeTextarea];
    fields.forEach(field => {
        if (field) {
            field.classList.remove('is-invalid', 'is-valid');
            const feedback = field.parentNode.querySelector('.invalid-feedback');
            if (feedback) {
                feedback.remove();
            }
        }
    });
}

function setFieldError(field, message) {
    if (field) {
        field.classList.add('is-invalid');

        // Remove existing feedback
        const existingFeedback = field.parentNode.querySelector('.invalid-feedback');
        if (existingFeedback) {
            existingFeedback.remove();
        }

        // Add new feedback
        const feedback = document.createElement('div');
        feedback.className = 'invalid-feedback';
        feedback.textContent = message;
        field.parentNode.appendChild(feedback);
    }
}

function clearCode() {
    console.log('Clearing code and resetting session...');

    // 1. Clear the textarea
    if (codeTextarea) {
        codeTextarea.value = '';
    }

    // 2. Clear specific question field
    const specificQuestionField = document.getElementById('specific_question');
    if (specificQuestionField) {
        specificQuestionField.value = '';
    }

    // 3. Reset form to default values
    if (languageSelect) {
        languageSelect.value = 'python'; // Reset to default
    }
    if (analysisTypeSelect) {
        analysisTypeSelect.value = 'explanation'; // Reset to default
    }
    const userLevelSelect = document.getElementById('user_level');
    if (userLevelSelect) {
        userLevelSelect.value = 'beginner'; // Reset to default
    }

    // 4. Clear all validation states from all form fields
    clearAllValidationStates();

    // 5. Hide any loading modals that might be stuck
    forceHideAllModals();

    // 6. Clear any error alerts
    clearErrorAlerts();

    // 7. Clear any previous results by redirecting to clean page
    // This ensures no leftover session state and is the most reliable method
    console.log('Clearing session and refreshing page...');

    // Optional: Call server to log the clear action
    fetch('/clear', { method: 'POST' }).catch(e => console.log('Clear endpoint call failed:', e));

    // Redirect to clean page (primary method)
    window.location.href = '/';
}

function clearAllValidationStates() {
    // Clear validation from all form fields
    const allFormFields = document.querySelectorAll('.form-control, .form-select');
    allFormFields.forEach(field => {
        field.classList.remove('is-invalid', 'is-valid');
    });

    // Remove all validation feedback messages
    const allFeedback = document.querySelectorAll('.invalid-feedback, .valid-feedback');
    allFeedback.forEach(feedback => feedback.remove());
}

function forceHideAllModals() {
    // Hide loading modal if it exists
    const loadingModalElement = document.getElementById('loadingModal');
    if (loadingModalElement) {
        loadingModalElement.style.display = 'none';
        loadingModalElement.classList.remove('show');
        loadingModalElement.setAttribute('aria-hidden', 'true');
    }

    // Remove any modal backdrops
    document.querySelectorAll('.modal-backdrop').forEach(backdrop => {
        backdrop.remove();
    });

    // Reset body state
    document.body.classList.remove('modal-open');
    document.body.style.overflow = '';
    document.body.style.paddingRight = '';
    document.body.style.marginRight = '';
}

function clearErrorAlerts() {
    // Remove any error alerts
    const alerts = document.querySelectorAll('.alert-danger, .alert-warning');
    alerts.forEach(alert => alert.remove());
}

// Timer removed - spinner now waits for actual server response

function showLoading() {
    console.log('Showing loading modal - will stay visible until /analyze responds...');

    if (loadingModal) {
        loadingModal.show();
    }

    if (analyzeBtn) {
        analyzeBtn.disabled = true;
        analyzeBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Analyzing...';
    }

    console.log('Loading modal shown - waiting for server response from /analyze endpoint');
}

function hideLoading() {
    console.log('hideLoading called - delegating to hideLoadingModal');
    hideLoadingModal();
}

// Results detection function removed - spinner now only hides on server response

function showError(message) {
    // Create error alert
    const alert = document.createElement('div');
    alert.className = 'alert alert-danger alert-dismissible fade show';
    alert.innerHTML = `
        <strong>Error:</strong> ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    // Insert at top of main content
    const main = document.querySelector('main');
    if (main) {
        main.insertBefore(alert, main.firstChild);
    }
}

function updatePlaceholder() {
    if (codeTextarea && languageSelect) {
        const language = languageSelect.value;
        const placeholders = {
            python: 'def hello_world():\n    print("Hello, World!")\n\nhello_world()',
            javascript: 'function helloWorld() {\n    console.log("Hello, World!");\n}\n\nhelloWorld();',
            java: 'public class HelloWorld {\n    public static void main(String[] args) {\n        System.out.println("Hello, World!");\n    }\n}',
            cpp: '#include <iostream>\nusing namespace std;\n\nint main() {\n    cout << "Hello, World!" << endl;\n    return 0;\n}',
            default: 'Paste your code here...'
        };

        codeTextarea.placeholder = placeholders[language] || placeholders.default;
    }
}

function updateAnalysisDescription() {
    // Could add dynamic descriptions based on analysis type
    // For now, this is a placeholder for future enhancements
}

function handleCodeInput(event) {
    // Handle tab key for proper indentation
    if (event.key === 'Tab') {
        event.preventDefault();
        const start = event.target.selectionStart;
        const end = event.target.selectionEnd;

        // Insert tab character
        event.target.value = event.target.value.substring(0, start) +
                           '    ' +
                           event.target.value.substring(end);

        // Move cursor
        event.target.selectionStart = event.target.selectionEnd = start + 4;
    }
}

function validateCode() {
    // Real-time code validation could be added here
    // For now, just trigger form validation
    validateForm();
}

// Load example code function - defined at the end to ensure codeExamples is available
function loadExample(language, exampleType) {
    console.log('loadExample called with:', language, exampleType);

    if (codeExamples[language] && codeExamples[language][exampleType]) {
        console.log('Found example code');

        // Set language
        if (languageSelect) {
            languageSelect.value = language;
        }

        // Set code
        if (codeTextarea) {
            codeTextarea.value = codeExamples[language][exampleType];
        }

        // Set analysis type to explanation for examples
        if (analysisTypeSelect) {
            analysisTypeSelect.value = 'explanation';
        }

        // Validate form
        if (typeof validateForm === 'function') {
            validateForm();
        }

        // Add visual feedback
        if (codeTextarea) {
            codeTextarea.classList.add('slide-up');
            setTimeout(() => {
                codeTextarea.classList.remove('slide-up');
            }, 300);
        }
    } else {
        console.error('Example not found:', language, exampleType);
        console.log('Available examples:', codeExamples);
    }
}

// Make loadExample globally available
window.loadExample = loadExample;
