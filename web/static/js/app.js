// HOMSA Web Interface JavaScript

class HOMSAWebInterface {
    constructor() {
        this.init();
    }

    init() {
        this.setupFileUpload();
        this.setupAnimations();
        this.setupProcessingPage();
        this.setupResultsPage();
        this.initTooltips();
        this.initComponents();
    }

    // File Upload Functionality
    setupFileUpload() {
        const uploadZone = document.getElementById('uploadZone');
        const fileInput = document.getElementById('audioFile');
        const fileNameDisplay = document.getElementById('fileName');
        const uploadForm = document.getElementById('uploadForm');
        const uploadButton = document.getElementById('uploadButton');

        if (!uploadZone || !fileInput) return;

        // Drag and drop handlers
        uploadZone.addEventListener('dragover', (e) => {
            e.preventDefault();
            uploadZone.classList.add('dragover');
        });

        uploadZone.addEventListener('dragleave', () => {
            uploadZone.classList.remove('dragover');
        });

        uploadZone.addEventListener('drop', (e) => {
            e.preventDefault();
            uploadZone.classList.remove('dragover');
            const files = e.dataTransfer.files;
            if (files.length > 0) {
                this.handleFileSelect(files[0]);
            }
        });

        // File input change handler
        fileInput.addEventListener('change', (e) => {
            if (e.target.files.length > 0) {
                this.handleFileSelect(e.target.files[0]);
            }
        });

        // Form submission with validation
        if (uploadForm) {
            uploadForm.addEventListener('submit', (e) => {
                if (!this.validateFile()) {
                    e.preventDefault();
                    this.showAlert('Please select a valid audio file.', 'danger');
                } else {
                    this.showUploadProgress();
                }
            });
        }
    }

    handleFileSelect(file) {
        const fileInput = document.getElementById('audioFile');
        const fileNameDisplay = document.getElementById('fileName');
        const uploadButton = document.getElementById('uploadButton');

        // Validate file type
        const validTypes = ['audio/mpeg', 'audio/mp3', 'audio/wav', 'audio/m4a', 'audio/flac', 'audio/aac', 'audio/ogg'];
        const validExtensions = ['.mp3', '.wav', '.m4a', '.flac', '.aac', '.ogg'];
        
        const isValidType = validTypes.includes(file.type) || 
                           validExtensions.some(ext => file.name.toLowerCase().endsWith(ext));

        if (!isValidType) {
            this.showAlert('Please select a valid audio file (MP3, WAV, M4A, FLAC, AAC, OGG).', 'danger');
            return;
        }

        // Check file size (100MB limit)
        const maxSize = 100 * 1024 * 1024; // 100MB
        if (file.size > maxSize) {
            this.showAlert('File size must be less than 100MB.', 'danger');
            return;
        }

        // Update UI
        if (fileNameDisplay) {
            fileNameDisplay.innerHTML = `
                <span class="file-name">
                    <i class="fas fa-file-audio me-2"></i>
                    ${file.name} (${this.formatFileSize(file.size)})
                </span>
            `;
        }

        if (uploadButton) {
            uploadButton.disabled = false;
            uploadButton.innerHTML = '<i class="fas fa-upload me-2"></i>Process Audio';
        }

        // Create new FileList and assign to input
        const dataTransfer = new DataTransfer();
        dataTransfer.items.add(file);
        fileInput.files = dataTransfer.files;
    }

    validateFile() {
        const fileInput = document.getElementById('audioFile');
        return fileInput && fileInput.files.length > 0;
    }

    showUploadProgress() {
        const uploadButton = document.getElementById('uploadButton');
        if (uploadButton) {
            uploadButton.disabled = true;
            uploadButton.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Uploading...';
        }
    }

    // Processing Page Functionality
    setupProcessingPage() {
        if (window.location.pathname.includes('/processing')) {
            this.startProcessingAnimation();
            this.pollProcessingStatus();
        }
    }

    startProcessingAnimation() {
        // Animate progress bars
        const progressBars = document.querySelectorAll('.progress-bar');
        progressBars.forEach((bar, index) => {
            setTimeout(() => {
                bar.style.width = '100%';
                bar.classList.add('progress-bar-animated');
            }, index * 2000);
        });

        // Animate processing steps
        const steps = document.querySelectorAll('.step');
        steps.forEach((step, index) => {
            setTimeout(() => {
                step.classList.add('text-success');
                const icon = step.querySelector('i');
                if (icon) {
                    icon.classList.add('fa-check');
                }
            }, index * 3000);
        });
    }

    pollProcessingStatus() {
        // In a real implementation, this would poll the server for status updates
        // For now, we'll simulate the processing completion
        setTimeout(() => {
            window.location.href = '/results';
        }, 15000); // Redirect to results after 15 seconds
    }

    // Results Page Functionality
    setupResultsPage() {
        if (window.location.pathname.includes('/results')) {
            this.animateResultsCards();
            this.setupDownloadButtons();
            this.setupCopyButtons();
            this.setupPrintButton();
        }
    }

    animateResultsCards() {
        const summaryCards = document.querySelectorAll('.summary-card');
        summaryCards.forEach((card, index) => {
            setTimeout(() => {
                card.style.opacity = '1';
                card.style.transform = 'translateY(0)';
                card.classList.add('fade-in-up');
            }, index * 200);
        });

        // Animate progress bars in confidence scores
        setTimeout(() => {
            const progressBars = document.querySelectorAll('.confidence-score .progress-bar');
            progressBars.forEach(bar => {
                const width = bar.getAttribute('aria-valuenow') + '%';
                bar.style.width = width;
            });
        }, 1000);
    }

    setupDownloadButtons() {
        const downloadButtons = document.querySelectorAll('[data-download]');
        downloadButtons.forEach(button => {
            button.addEventListener('click', (e) => {
                const format = button.getAttribute('data-download');
                this.downloadResults(format);
            });
        });
    }

    downloadResults(format) {
        // Get the results data from the page
        const resultsData = this.extractResultsData();
        
        let content, filename, mimeType;
        
        switch (format) {
            case 'json':
                content = JSON.stringify(resultsData, null, 2);
                filename = 'homsa-results.json';
                mimeType = 'application/json';
                break;
            case 'txt':
                content = this.formatAsText(resultsData);
                filename = 'homsa-results.txt';
                mimeType = 'text/plain';
                break;
            case 'csv':
                content = this.formatAsCSV(resultsData);
                filename = 'homsa-results.csv';
                mimeType = 'text/csv';
                break;
            default:
                return;
        }

        this.downloadFile(content, filename, mimeType);
    }

    extractResultsData() {
        const data = {
            meeting_info: {},
            action_items: [],
            decisions: [],
            blockers: [],
            conflicts: [],
            key_topics: []
        };

        // Extract meeting info
        const infoItems = document.querySelectorAll('.meeting-info .info-item');
        infoItems.forEach(item => {
            const key = item.querySelector('.text-muted').textContent.replace(':', '');
            const value = item.querySelector('.fw-bold').textContent;
            data.meeting_info[key] = value;
        });

        // Extract action items
        const actionItems = document.querySelectorAll('.action-item');
        actionItems.forEach(item => {
            const description = item.querySelector('p').textContent;
            const assignee = item.querySelector('.text-muted').textContent.replace('Assigned to: ', '');
            data.action_items.push({ description, assignee });
        });

        // Extract decisions
        const decisions = document.querySelectorAll('.decision-item');
        decisions.forEach(item => {
            data.decisions.push(item.querySelector('p').textContent);
        });

        // Extract blockers
        const blockers = document.querySelectorAll('.blocker-item');
        blockers.forEach(item => {
            data.blockers.push(item.querySelector('p').textContent);
        });

        // Extract key topics
        const topics = document.querySelectorAll('.topic-tags .badge');
        topics.forEach(topic => {
            data.key_topics.push(topic.textContent);
        });

        return data;
    }

    formatAsText(data) {
        let text = 'HOMSA Meeting Analysis Results\n';
        text += '=' .repeat(40) + '\n\n';

        if (data.meeting_info.Duration) {
            text += `Duration: ${data.meeting_info.Duration}\n`;
        }
        text += '\n';

        if (data.action_items.length > 0) {
            text += 'ACTION ITEMS:\n';
            text += '-' .repeat(15) + '\n';
            data.action_items.forEach((item, i) => {
                text += `${i + 1}. ${item.description}\n`;
                if (item.assignee) text += `   Assigned to: ${item.assignee}\n`;
            });
            text += '\n';
        }

        if (data.decisions.length > 0) {
            text += 'DECISIONS:\n';
            text += '-' .repeat(10) + '\n';
            data.decisions.forEach((decision, i) => {
                text += `${i + 1}. ${decision}\n`;
            });
            text += '\n';
        }

        if (data.blockers.length > 0) {
            text += 'BLOCKERS:\n';
            text += '-' .repeat(9) + '\n';
            data.blockers.forEach((blocker, i) => {
                text += `${i + 1}. ${blocker}\n`;
            });
            text += '\n';
        }

        if (data.key_topics.length > 0) {
            text += 'KEY TOPICS:\n';
            text += '-' .repeat(11) + '\n';
            text += data.key_topics.join(', ') + '\n';
        }

        return text;
    }

    formatAsCSV(data) {
        let csv = 'Type,Description,Assignee\n';
        
        data.action_items.forEach(item => {
            csv += `"Action Item","${item.description.replace(/"/g, '""')}","${item.assignee || ''}"\n`;
        });

        data.decisions.forEach(decision => {
            csv += `"Decision","${decision.replace(/"/g, '""')}",""\n`;
        });

        data.blockers.forEach(blocker => {
            csv += `"Blocker","${blocker.replace(/"/g, '""')}",""\n`;
        });

        return csv;
    }

    downloadFile(content, filename, mimeType) {
        const blob = new Blob([content], { type: mimeType });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        window.URL.revokeObjectURL(url);
    }

    setupCopyButtons() {
        const copyButtons = document.querySelectorAll('[data-copy]');
        copyButtons.forEach(button => {
            button.addEventListener('click', (e) => {
                const target = button.getAttribute('data-copy');
                const element = document.querySelector(target);
                if (element) {
                    this.copyToClipboard(element.textContent);
                    this.showAlert('Copied to clipboard!', 'success');
                }
            });
        });
    }

    setupPrintButton() {
        const printButton = document.getElementById('printResults');
        if (printButton) {
            printButton.addEventListener('click', () => {
                window.print();
            });
        }
    }

    // General Animations
    setupAnimations() {
        // Intersection Observer for scroll animations
        const observerOptions = {
            threshold: 0.1,
            rootMargin: '0px 0px -50px 0px'
        };

        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('fade-in-up');
                }
            });
        }, observerOptions);

        // Observe elements with animation class
        document.querySelectorAll('.animate-on-scroll').forEach(el => {
            observer.observe(el);
        });
    }

    // Utility Functions
    formatFileSize(bytes) {
        if (bytes === 0) return '0 Bytes';
        const k = 1024;
        const sizes = ['Bytes', 'KB', 'MB', 'GB'];
        const i = Math.floor(Math.log(bytes) / Math.log(k));
        return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
    }

    showAlert(message, type = 'info') {
        const alertContainer = document.getElementById('alertContainer') || document.body;
        const alert = document.createElement('div');
        alert.className = `alert alert-${type} alert-dismissible fade show`;
        alert.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        
        alertContainer.appendChild(alert);
        
        // Auto-dismiss after 5 seconds
        setTimeout(() => {
            alert.remove();
        }, 5000);
    }

    copyToClipboard(text) {
        if (navigator.clipboard) {
            navigator.clipboard.writeText(text);
        } else {
            // Fallback for older browsers
            const textArea = document.createElement('textarea');
            textArea.value = text;
            document.body.appendChild(textArea);
            textArea.select();
            document.execCommand('copy');
            document.body.removeChild(textArea);
        }
    }

    initTooltips() {
        // Initialize Bootstrap tooltips
        const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
        tooltipTriggerList.map(function (tooltipTriggerEl) {
            return new bootstrap.Tooltip(tooltipTriggerEl);
        });
    }

    initComponents() {
        // Initialize any other Bootstrap components
        const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
        popoverTriggerList.map(function (popoverTriggerEl) {
            return new bootstrap.Popover(popoverTriggerEl);
        });
    }
}

// Search functionality for results page
class ResultsSearch {
    constructor() {
        this.setupSearch();
    }

    setupSearch() {
        const searchInput = document.getElementById('searchResults');
        if (!searchInput) return;

        searchInput.addEventListener('input', (e) => {
            const query = e.target.value.toLowerCase();
            this.filterResults(query);
        });
    }

    filterResults(query) {
        const items = document.querySelectorAll('.action-item, .decision-item, .blocker-item, .conflict-item');
        
        items.forEach(item => {
            const text = item.textContent.toLowerCase();
            const isVisible = text.includes(query);
            
            item.style.display = isVisible ? 'block' : 'none';
            
            // Highlight matching text
            if (query && isVisible) {
                this.highlightText(item, query);
            } else {
                this.removeHighlight(item);
            }
        });
    }

    highlightText(element, query) {
        const textNodes = this.getTextNodes(element);
        textNodes.forEach(node => {
            const text = node.textContent;
            const regex = new RegExp(query, 'gi');
            if (regex.test(text)) {
                const highlightedHTML = text.replace(regex, '<mark>$&</mark>');
                const span = document.createElement('span');
                span.innerHTML = highlightedHTML;
                node.parentNode.replaceChild(span, node);
            }
        });
    }

    removeHighlight(element) {
        const marks = element.querySelectorAll('mark');
        marks.forEach(mark => {
            const parent = mark.parentNode;
            parent.replaceChild(document.createTextNode(mark.textContent), mark);
            parent.normalize();
        });
    }

    getTextNodes(element) {
        const textNodes = [];
        const walker = document.createTreeWalker(
            element,
            NodeFilter.SHOW_TEXT,
            null,
            false
        );
        
        let node;
        while (node = walker.nextNode()) {
            textNodes.push(node);
        }
        
        return textNodes;
    }
}

// Demo functionality
function startDemo() {
    const homsaInterface = new HOMSAWebInterface();
    
    // Show processing message
    homsaInterface.showAlert('Starting demo with sample audio file...', 'info');
    
    // Submit demo form
    const demoForm = document.getElementById('demoForm');
    if (demoForm) {
        demoForm.submit();
    } else {
        homsaInterface.showAlert('Demo form not found. Please refresh the page.', 'error');
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    new HOMSAWebInterface();
    new ResultsSearch();
    
    // Add any page-specific initializations
    if (document.getElementById('uploadZone')) {
        // Add file type validation messages
        const uploadZone = document.getElementById('uploadZone');
        const supportedFormats = document.createElement('p');
        supportedFormats.className = 'text-muted small mt-2 mb-0';
        supportedFormats.textContent = 'Supported formats: MP3, WAV, M4A, FLAC, AAC, OGG (max 100MB)';
        uploadZone.appendChild(supportedFormats);
    }
});

// Add smooth scrolling for internal links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth',
                block: 'start'
            });
        }
    });
});

// Handle network errors gracefully
window.addEventListener('online', function() {
    console.log('Connection restored');
});

window.addEventListener('offline', function() {
    console.log('Connection lost');
    const homsaInterface = new HOMSAWebInterface();
    homsaInterface.showAlert('Connection lost. Please check your internet connection.', 'warning');
});