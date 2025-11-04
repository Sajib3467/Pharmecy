// Custom JavaScript for Bokkor Pharmacy

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function(tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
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

    // Add animation classes when elements come into view
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
            }
        });
    }, observerOptions);

    // Observe elements for animation
    document.querySelectorAll('.product-card, .category-card, .feature-item, .stat-item').forEach(el => {
        observer.observe(el);
    });

    // Cart quantity controls
    const quantityInputs = document.querySelectorAll('.quantity-input');
    quantityInputs.forEach(input => {
        input.addEventListener('change', function() {
            const min = parseInt(this.min) || 1;
            const max = parseInt(this.max) || 999;
            let value = parseInt(this.value);

            if (isNaN(value) || value < min) {
                this.value = min;
            } else if (value > max) {
                this.value = max;
                showNotification(`সর্বোচ্চ ${max}টি পণ্য অর্ডার করা যাবে`, 'warning');
            }
        });
    });

    // Add to cart with loading state
    const addToCartBtns = document.querySelectorAll('.add-to-cart-btn');
    addToCartBtns.forEach(btn => {
        btn.addEventListener('click', function(e) {
            const originalText = this.innerHTML;
            this.innerHTML = '<span class="loading"></span> যোগ করা হচ্ছে...';
            this.disabled = true;

            // Re-enable button after 3 seconds (in case of redirect failure)
            setTimeout(() => {
                this.innerHTML = originalText;
                this.disabled = false;
            }, 3000);
        });
    });

    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            if (alert.parentNode) {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            }
        }, 5000);
    });

    // Product image zoom on hover
    const productImages = document.querySelectorAll('.product-image');
    productImages.forEach(img => {
        img.addEventListener('mouseenter', function() {
            this.style.transform = 'scale(1.05)';
            this.style.transition = 'transform 0.3s ease';
        });

        img.addEventListener('mouseleave', function() {
            this.style.transform = 'scale(1)';
        });
    });

    // Search functionality with Bengali support
    const searchForm = document.querySelector('.navbar form[action*="search"]');
    if (searchForm) {
        const searchInput = searchForm.querySelector('input[name="q"]');

        // Add search suggestions (placeholder for future implementation)
        searchInput.addEventListener('input', function() {
            const query = this.value.trim();
            if (query.length > 2) {
                // Future: Implement search suggestions here
                console.log('Searching for:', query);
            }
        });

        // Enhanced search with Enter key
        searchInput.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                e.preventDefault();
                searchForm.submit();
            }
        });
    }

    // Form validation enhancements
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const requiredFields = this.querySelectorAll('[required]');
            let isValid = true;

            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    field.classList.add('is-invalid');
                    isValid = false;
                } else {
                    field.classList.remove('is-invalid');
                    field.classList.add('is-valid');
                }
            });

            // Email validation
            const emailFields = this.querySelectorAll('input[type="email"]');
            emailFields.forEach(field => {
                if (field.value) {
                    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                    if (!emailRegex.test(field.value)) {
                        field.classList.add('is-invalid');
                        isValid = false;
                    }
                }
            });

            // Phone validation for Bangladeshi numbers
            const phoneFields = this.querySelectorAll('input[name*="phone"]');
            phoneFields.forEach(field => {
                if (field.value) {
                    const phoneRegex = /^(\+88)?01[3-9]\d{8}$/;
                    if (!phoneRegex.test(field.value.replace(/\s+/g, ''))) {
                        field.classList.add('is-invalid');
                        showNotification('সঠিক মোবাইল নম্বর দিন (উদাহরণ: 01700123456)', 'error');
                        isValid = false;
                    }
                }
            });

            if (!isValid) {
                e.preventDefault();
                showNotification('সকল তথ্য সঠিকভাবে পূরণ করুন', 'error');
            }
        });
    });

    // Counter animation for statistics
    function animateCounters() {
        const counters = document.querySelectorAll('.stat-number, .counter');
        counters.forEach(counter => {
            const target = parseInt(counter.getAttribute('data-target'));
            if (target) {
                const increment = target / 50;
                let current = 0;

                const timer = setInterval(() => {
                    current += increment;
                    if (current >= target) {
                        current = target;
                        clearInterval(timer);
                    }
                    counter.textContent = Math.floor(current);
                }, 30);
            }
        });
    }

    // Trigger counter animation when stats section is visible
    const statsSection = document.querySelector('.stats-section');
    if (statsSection) {
        const statsObserver = new IntersectionObserver(function(entries) {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    animateCounters();
                    statsObserver.unobserve(entry.target);
                }
            });
        });
        statsObserver.observe(statsSection);
    }

    // Also observe sections that contain counter elements
    const counterElements = document.querySelectorAll('.counter');
    counterElements.forEach(counter => {
        const section = counter.closest('section');
        if (section && !section.hasAttribute('data-counter-observed')) {
            section.setAttribute('data-counter-observed', 'true');
            const observer = new IntersectionObserver(function(entries) {
                entries.forEach(entry => {
                    if (entry.isIntersecting) {
                        animateCounters();
                        observer.unobserve(entry.target);
                    }
                });
            });
            observer.observe(section);
        }
    });

    // Enhanced cart functionality
    function updateCartUI() {
        const cartItems = document.querySelectorAll('.cart-item');
        let subtotal = 0;

        cartItems.forEach(item => {
            const price = parseFloat(item.dataset.price || 0);
            const quantityInput = item.querySelector('.quantity-input');
            const quantity = parseInt(quantityInput ? quantityInput.value : 0);
            subtotal += price * quantity;
        });

        const subtotalElement = document.querySelector('#cart-subtotal');
        if (subtotalElement) {
            subtotalElement.textContent = '৳' + subtotal.toFixed(2);
        }

        const totalElement = document.querySelector('#cart-total');
        if (totalElement) {
            totalElement.textContent = '৳' + subtotal.toFixed(2);
        }
    }

    // Update cart totals on quantity change
    document.querySelectorAll('.quantity-input').forEach(input => {
        input.addEventListener('change', updateCartUI);
    });

    // Initialize cart UI if on cart page
    if (document.querySelector('.cart-table')) {
        updateCartUI();
    }

    // Loading overlay for forms
    function showLoadingOverlay(message = 'অপেক্ষা করুন...') {
        const overlay = document.createElement('div');
        overlay.className = 'loading-overlay';
        overlay.innerHTML = `
            <div class="d-flex align-items-center justify-content-center h-100">
                <div class="text-center text-white">
                    <div class="spinner-border mb-3" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                    <div>${message}</div>
                </div>
            </div>
        `;
        overlay.style.cssText = `
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0,0,0,0.7);
            z-index: 9999;
            display: flex;
            align-items: center;
            justify-content: center;
        `;
        document.body.appendChild(overlay);
        return overlay;
    }

    // Enhanced form submissions
    const checkoutForm = document.querySelector('#checkout-form');
    if (checkoutForm) {
        checkoutForm.addEventListener('submit', function(e) {
            const overlay = showLoadingOverlay('অর্ডার প্রক্রিয়া করা হচ্ছে...');

            // Remove overlay after 10 seconds as fallback
            setTimeout(() => {
                if (document.body.contains(overlay)) {
                    document.body.removeChild(overlay);
                }
            }, 10000);
        });
    }
});

// Utility functions
function showNotification(message, type = 'info') {
    // Map types to Bootstrap alert classes
    const alertClass = {
        'info': 'alert-info',
        'success': 'alert-success',
        'warning': 'alert-warning',
        'error': 'alert-danger',
        'danger': 'alert-danger'
    }[type] || 'alert-info';

    const alertDiv = document.createElement('div');
    alertDiv.className = `alert ${alertClass} alert-dismissible fade show`;
    alertDiv.role = 'alert';
    alertDiv.innerHTML = `
        <i class="fas fa-info-circle me-2"></i>${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    const container = document.querySelector('.container');
    if (container) {
        container.insertBefore(alertDiv, container.firstChild);

        // Auto-hide after 5 seconds
        setTimeout(() => {
            if (document.body.contains(alertDiv)) {
                const bsAlert = new bootstrap.Alert(alertDiv);
                bsAlert.close();
            }
        }, 5000);
    }
}

function formatPrice(price) {
    return '৳' + parseFloat(price).toLocaleString('bn-BD', {
        minimumFractionDigits: 2,
        maximumFractionDigits: 2
    });
}

function formatNumber(num) {
    return num.toLocaleString('bn-BD');
}

// Bengali number conversion (if needed)
function toBengaliNumber(englishNumber) {
    const englishToBengali = {
        '0': '০',
        '1': '১',
        '2': '২',
        '3': '৩',
        '4': '৪',
        '5': '৫',
        '6': '৬',
        '7': '৭',
        '8': '৮',
        '9': '৯'
    };

    return englishNumber.toString().replace(/\d/g, digit => englishToBengali[digit]);
}

// Add loading state to buttons
function addLoadingState(button, text = 'লোড হচ্ছে...') {
    const originalText = button.innerHTML;
    button.innerHTML = `<span class="loading"></span> ${text}`;
    button.disabled = true;

    return function() {
        button.innerHTML = originalText;
        button.disabled = false;
    };
}

// Initialize page enhancements
function initPageEnhancements() {
    // Add hover effects to cards
    document.querySelectorAll('.card').forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-2px)';
        });

        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });

    // Enhanced image loading
    document.querySelectorAll('img').forEach(img => {
        img.addEventListener('error', function() {
            this.src = 'https://via.placeholder.com/300x200?text=ছবি+লোড+হচ্ছে+না';
        });
    });
}

// Call initialization function
initPageEnhancements();