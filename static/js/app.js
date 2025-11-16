// Global state
let categories = {};
let selectedCategories = new Set();
let currentDeals = [];

// Initialize the application
document.addEventListener('DOMContentLoaded', () => {
    loadCategories();
    setupEventListeners();
});

// Load available categories from API
async function loadCategories() {
    try {
        const response = await fetch('/api/categories');
        const data = await response.json();
        
        if (data.success) {
            categories = data.categories;
            renderCategories();
        } else {
            showError('Failed to load categories');
        }
    } catch (error) {
        console.error('Error loading categories:', error);
        showError('Failed to connect to server');
    }
}

// Render category selection cards
function renderCategories() {
    const categoryGrid = document.getElementById('categoryGrid');
    categoryGrid.innerHTML = '';
    
    const categoryIcons = {
        'electronics': '📱',
        'electric': '💡',
        'fruits': '🍎',
        'clothes': '👕',
        'sports': '⚽',
        'home': '🏠',
        'books': '📚',
        'toys': '🧸'
    };
    
    Object.entries(categories).forEach(([key, displayName]) => {
        const card = document.createElement('div');
        card.className = 'category-card';
        card.dataset.category = key;
        
        const icon = categoryIcons[key] || '🛍️';
        
        card.innerHTML = `
            <input type="checkbox" id="cat-${key}" value="${key}">
            <div class="category-icon">${icon}</div>
            <div class="category-name">${displayName}</div>
        `;
        
        card.addEventListener('click', (e) => {
            if (e.target.type !== 'checkbox') {
                const checkbox = card.querySelector('input[type="checkbox"]');
                checkbox.checked = !checkbox.checked;
                toggleCategory(key, checkbox.checked);
            } else {
                toggleCategory(key, e.target.checked);
            }
        });
        
        const checkbox = card.querySelector('input[type="checkbox"]');
        checkbox.addEventListener('change', (e) => {
            toggleCategory(key, e.target.checked);
        });
        
        categoryGrid.appendChild(card);
    });
}

// Toggle category selection
function toggleCategory(category, isSelected) {
    const card = document.querySelector(`[data-category="${category}"]`);
    
    if (isSelected) {
        selectedCategories.add(category);
        card.classList.add('selected');
    } else {
        selectedCategories.delete(category);
        card.classList.remove('selected');
    }
}

// Setup event listeners
function setupEventListeners() {
    document.getElementById('selectAllBtn').addEventListener('click', selectAllCategories);
    document.getElementById('clearAllBtn').addEventListener('click', clearAllCategories);
    document.getElementById('scrapeBtn').addEventListener('click', scrapeDeals);
    document.getElementById('sortSelect').addEventListener('change', sortDeals);
    document.getElementById('sourceFilter').addEventListener('change', filterDeals);
}

// Select all categories
function selectAllCategories() {
    Object.keys(categories).forEach(category => {
        selectedCategories.add(category);
        const card = document.querySelector(`[data-category="${category}"]`);
        const checkbox = card.querySelector('input[type="checkbox"]');
        checkbox.checked = true;
        card.classList.add('selected');
    });
}

// Clear all categories
function clearAllCategories() {
    selectedCategories.clear();
    document.querySelectorAll('.category-card').forEach(card => {
        card.classList.remove('selected');
        const checkbox = card.querySelector('input[type="checkbox"]');
        checkbox.checked = false;
    });
}

// Scrape deals
async function scrapeDeals() {
    if (selectedCategories.size === 0) {
        showError('Please select at least one category');
        return;
    }
    
    // Show loading indicator
    document.getElementById('loadingIndicator').classList.remove('hidden');
    document.getElementById('resultsSection').classList.add('hidden');
    document.getElementById('errorSection').classList.add('hidden');
    
    try {
        const response = await fetch('/api/scrape', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                categories: Array.from(selectedCategories)
            })
        });
        
        const data = await response.json();
        
        document.getElementById('loadingIndicator').classList.add('hidden');
        
        if (data.success) {
            currentDeals = data.deals;
            renderDeals(currentDeals);
            updateSourceFilter(data.deals);
            document.getElementById('resultsSection').classList.remove('hidden');
            document.getElementById('resultsCount').textContent = data.count;
        } else {
            showError(data.error || 'Failed to scrape deals');
        }
    } catch (error) {
        document.getElementById('loadingIndicator').classList.add('hidden');
        console.error('Error scraping deals:', error);
        showError('Failed to connect to server. Please try again.');
    }
}

// Render deals
function renderDeals(deals) {
    const dealsGrid = document.getElementById('dealsGrid');
    dealsGrid.innerHTML = '';
    
    if (deals.length === 0) {
        dealsGrid.innerHTML = '<p style="grid-column: 1/-1; text-align: center; padding: 40px; color: var(--text-secondary);">No deals found. Try selecting different categories.</p>';
        return;
    }
    
    deals.forEach(deal => {
        const card = document.createElement('div');
        card.className = 'deal-card';
        
        const discountBadge = deal.discount_percent > 0 
            ? `<span class="deal-discount">${deal.discount_percent}% OFF</span>`
            : '';
        
        const originalPrice = deal.original_price 
            ? `<span class="deal-original-price">₹${deal.original_price.toFixed(2)}</span>`
            : '';
        
        card.innerHTML = `
            <img src="${deal.image_url || 'https://via.placeholder.com/300x200?text=No+Image'}" 
                 alt="${deal.title}" 
                 class="deal-image"
                 onerror="this.src='https://via.placeholder.com/300x200?text=No+Image'">
            <div class="deal-content">
                <h3 class="deal-title">${deal.title}</h3>
                <div class="deal-pricing">
                    <span class="deal-price">₹${deal.price.toFixed(2)}</span>
                    ${originalPrice}
                    ${discountBadge}
                </div>
                <div class="deal-meta">
                    <span class="deal-source" data-source="${deal.source}">${deal.source}</span>
                    <span class="deal-category">${deal.category}</span>
                </div>
                <a href="${deal.url}" target="_blank" rel="noopener noreferrer" class="deal-link">
                    View Deal →
                </a>
            </div>
        `;
        
        dealsGrid.appendChild(card);
    });
}

// Update source filter dropdown
function updateSourceFilter(deals) {
    const sourceFilter = document.getElementById('sourceFilter');
    const sources = [...new Set(deals.map(deal => deal.source))];
    
    // Clear existing options except "All Sources"
    sourceFilter.innerHTML = '<option value="all">All Sources</option>';
    
    sources.forEach(source => {
        const option = document.createElement('option');
        option.value = source;
        option.textContent = source;
        sourceFilter.appendChild(option);
    });
}

// Sort deals
function sortDeals() {
    const sortBy = document.getElementById('sortSelect').value;
    let sorted = [...currentDeals];
    
    switch (sortBy) {
        case 'discount':
            sorted.sort((a, b) => (b.discount_percent || 0) - (a.discount_percent || 0));
            break;
        case 'price-low':
            sorted.sort((a, b) => a.price - b.price);
            break;
        case 'price-high':
            sorted.sort((a, b) => b.price - a.price);
            break;
        case 'name':
            sorted.sort((a, b) => a.title.localeCompare(b.title));
            break;
    }
    
    renderDeals(sorted);
}

// Filter deals by source
function filterDeals() {
    const source = document.getElementById('sourceFilter').value;
    
    if (source === 'all') {
        renderDeals(currentDeals);
    } else {
        const filtered = currentDeals.filter(deal => deal.source === source);
        renderDeals(filtered);
    }
}

// Show error message
function showError(message) {
    const errorSection = document.getElementById('errorSection');
    const errorText = document.getElementById('errorText');
    errorText.textContent = message;
    errorSection.classList.remove('hidden');
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        errorSection.classList.add('hidden');
    }, 5000);
}

