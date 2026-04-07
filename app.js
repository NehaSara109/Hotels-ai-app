// Global variables
let currentUser = null;
let currentHotelToBook = null;
let currentHotelDetails = null;
let comparedHotels = [];

// Initialize the app
document.addEventListener('DOMContentLoaded', function() {
  initializeApp();
  checkAuthStatus();
});

function toggleCompare(hotelId, hotelName) {
  const index = comparedHotels.findIndex(h => h.id === hotelId);
  
  if (index > -1) {
    comparedHotels.splice(index, 1);
    showToast('Removed from comparison', 'info');
  } else {
    if (comparedHotels.length >= 3) {
      showToast('You can compare up to 3 hotels at once', 'warning');
      return;
    }
    
    comparedHotels.push({ id: hotelId, name: hotelName });
    showToast('Added to comparison', 'success');
  }
  
  updateCompareButton(hotelId);
  updateCompareUI();
}

function updateCompareButton(hotelId) {
  const buttons = document.querySelectorAll(`button[onclick*="toggleCompare('${hotelId}'"]`);
  buttons.forEach(button => {
    const isCompared = comparedHotels.some(h => h.id === hotelId);
    button.innerHTML = isCompared ? 
      '<i class="fas fa-balance-scale"></i> Remove' : 
      '<i class="fas fa-balance-scale"></i> Compare';
    button.className = isCompared ? 'btn btn-success' : 'btn btn-outline';
  });
}

function updateCompareUI() {
  let compareBar = document.getElementById('compareBar');
  if (!compareBar) {
    // Create compare bar if it doesn't exist
    const bar = document.createElement('div');
    bar.id = 'compareBar';
    bar.className = 'compare-bar';
    bar.innerHTML = `
      <div class="compare-bar-content">
        <span id="compareCount">0 hotels selected</span>
        <button id="compareBtn" class="btn btn-primary" onclick="showComparison()" disabled>
          <i class="fas fa-balance-scale"></i> Compare Hotels
        </button>
        <button class="btn btn-outline" onclick="clearComparison()">
          <i class="fas fa-times"></i> Clear
        </button>
      </div>
    `;
    document.body.appendChild(bar);
    compareBar = bar;
  }
  
  const compareCount = document.getElementById('compareCount');
  const compareBtn = document.getElementById('compareBtn');
  
  compareCount.textContent = `${comparedHotels.length} hotel${comparedHotels.length !== 1 ? 's' : ''} selected`;
  compareBtn.disabled = comparedHotels.length < 2;
  
  compareBar.style.display = comparedHotels.length > 0 ? 'block' : 'none';
}

function clearComparison() {
  comparedHotels = [];
  updateCompareUI();
  // Reset all compare buttons
  document.querySelectorAll('button[onclick*="toggleCompare"]').forEach(button => {
    button.innerHTML = '<i class="fas fa-balance-scale"></i> Compare';
    button.className = 'btn btn-outline';
  });
}

function showComparison() {
  if (comparedHotels.length < 2) return;
  
  // Fetch details for all compared hotels
  const promises = comparedHotels.map(hotel => 
    fetch(`/hotel/${hotel.id}`).then(res => res.json())
  );
  
  Promise.all(promises).then(results => {
    const hotels = results.map(result => result.hotel);
    showComparisonModal(hotels);
  }).catch(error => {
    console.error('Error loading hotel details:', error);
    showError('Failed to load hotel details for comparison.');
  });
}

function showComparisonModal(hotels) {
  const modal = document.createElement('div');
  modal.id = 'comparisonModal';
  modal.className = 'modal';
  modal.innerHTML = `
    <div class="modal-content comparison-modal">
      <div class="modal-header">
        <h3>Hotel Comparison</h3>
        <span class="modal-close">&times;</span>
      </div>
      <div class="modal-body">
        <div class="comparison-table">
          <div class="comparison-row comparison-header">
            <div class="comparison-cell">Feature</div>
            ${hotels.map(hotel => `
              <div class="comparison-cell">
                <img src="${hotel.image}" alt="${hotel.name}" class="comparison-image">
                <h4>${hotel.name}</h4>
              </div>
            `).join('')}
          </div>
          
          <div class="comparison-row">
            <div class="comparison-cell">Location</div>
            ${hotels.map(hotel => `<div class="comparison-cell">${hotel.location}</div>`).join('')}
          </div>
          
          <div class="comparison-row">
            <div class="comparison-cell">Price per Night</div>
            ${hotels.map(hotel => `<div class="comparison-cell">$${hotel.price}/night</div>`).join('')}
          </div>
          
          <div class="comparison-row">
            <div class="comparison-cell">Rating</div>
            ${hotels.map(hotel => `
              <div class="comparison-cell">
                <i class="fas fa-star"></i> ${hotel.rating}
              </div>
            `).join('')}
          </div>
          
          <div class="comparison-row">
            <div class="comparison-cell">Amenities</div>
            ${hotels.map(hotel => `
              <div class="comparison-cell">
                ${hotel.amenities.slice(0, 3).join(', ')}${hotel.amenities.length > 3 ? '...' : ''}
              </div>
            `).join('')}
          </div>
          
          <div class="comparison-row">
            <div class="comparison-cell">Actions</div>
            ${hotels.map(hotel => `
              <div class="comparison-cell">
                <button class="btn btn-primary" onclick="viewHotelDetails('${hotel.id}')">
                  View Details
                </button>
                <button class="btn btn-secondary" onclick="openBookingModal('${hotel.id}', '${hotel.name}', '$${hotel.price}/night', '${hotel.rating}')">
                  Book Now
                </button>
              </div>
            `).join('')}
          </div>
        </div>
      </div>
    </div>
  `;
  
  document.body.appendChild(modal);
  openModal('comparisonModal');
}

function initializeApp() {
  // Form submission handlers
  const searchForm = document.getElementById('searchForm');
  if (searchForm) {
    searchForm.addEventListener('submit', handleAdvancedSearch);
  }

  // Modal handlers
  setupModalHandlers();

  // User menu handlers
  setupUserMenuHandlers();

  // Homepage helpers
  setupCategoryFilters();
  setupDateInputs();

  // Load initial hotels
  loadHotels();
}

function setupCategoryFilters() {
  const propertyTypeInput = document.getElementById('propertyType');
  const categoryButtons = document.querySelectorAll('.category-pill');

  if (!propertyTypeInput || categoryButtons.length === 0) {
    return;
  }

  categoryButtons.forEach(button => {
    button.addEventListener('click', () => {
      categoryButtons.forEach(item => item.classList.remove('active'));
      button.classList.add('active');
      propertyTypeInput.value = button.dataset.propertyType || '';
      handleAdvancedSearch(new Event('submit'));
    });
  });
}

function setupDateInputs() {
  const checkInInput = document.getElementById('checkIn');
  const checkOutInput = document.getElementById('checkOut');

  if (!checkInInput || !checkOutInput) {
    return;
  }

  const today = new Date();
  const tomorrow = new Date(today);
  tomorrow.setDate(today.getDate() + 1);

  checkInInput.min = today.toISOString().split('T')[0];
  checkOutInput.min = tomorrow.toISOString().split('T')[0];

  checkInInput.addEventListener('change', () => {
    if (!checkInInput.value) {
      return;
    }

    const nextDay = new Date(checkInInput.value);
    nextDay.setDate(nextDay.getDate() + 1);
    checkOutInput.min = nextDay.toISOString().split('T')[0];

    if (checkOutInput.value && checkOutInput.value <= checkInInput.value) {
      checkOutInput.value = nextDay.toISOString().split('T')[0];
    }
  });
}

function setupModalHandlers() {
  // Close modals when clicking outside or on close button
  document.querySelectorAll('.modal').forEach(modal => {
    const closeBtn = modal.querySelector('.modal-close');
    if (closeBtn) {
      closeBtn.addEventListener('click', () => closeModal(modal.id));
    }

    modal.addEventListener('click', function(e) {
      if (e.target === modal) {
        closeModal(modal.id);
      }
    });
  });

  // Specific modal forms
  const loginForm = document.getElementById('loginForm');
  const signupForm = document.getElementById('signupForm');
  const bookingForm = document.getElementById('bookingForm');
  const reviewForm = document.getElementById('reviewForm');
  const preferencesForm = document.getElementById('preferencesForm');

  if (loginForm) loginForm.addEventListener('submit', handleLogin);
  if (signupForm) signupForm.addEventListener('submit', handleSignup);
  if (bookingForm) bookingForm.addEventListener('submit', handleBooking);
  if (reviewForm) reviewForm.addEventListener('submit', handleReviewSubmit);
  if (preferencesForm) preferencesForm.addEventListener('submit', savePreferences);
}

function setupUserMenuHandlers() {
  const userMenuBtn = document.getElementById('userMenuBtn');
  const userMenu = document.getElementById('userMenu');

  if (userMenuBtn && userMenu) {
    userMenuBtn.addEventListener('click', function(e) {
      e.stopPropagation();
      userMenu.classList.toggle('show');
    });

    document.addEventListener('click', function() {
      userMenu.classList.remove('show');
    });
  }
}

function checkAuthStatus() {
  const token = localStorage.getItem('authToken');
  if (token) {
    // Verify token with server
    fetch('/verify-token', {
      headers: { 'Authorization': `Bearer ${token}` }
    })
    .then(res => res.json())
    .then(data => {
      if (data.user) {
        currentUser = data.user;
        updateUIForLoggedInUser();
      } else {
        localStorage.removeItem('authToken');
      }
    })
    .catch(() => {
      localStorage.removeItem('authToken');
    });
  }
}

function updateUIForLoggedInUser() {
  const loginLink = document.getElementById('loginLink');
  const signupLink = document.getElementById('signupLink');
  const userMenu = document.getElementById('userMenu');
  const userName = document.getElementById('userName');

  if (loginLink) loginLink.style.display = 'none';
  if (signupLink) signupLink.style.display = 'none';
  if (userMenu) userMenu.style.display = 'block';
  if (userName) userName.textContent = currentUser.username;
}

function handleAdvancedSearch(e) {
  if (e && typeof e.preventDefault === 'function') {
    e.preventDefault();
  }

  const form = document.getElementById('searchForm');
  const formData = new FormData(form);
  const searchParams = {
    location: formData.get('location') || '',
    check_in: formData.get('checkIn') || '',
    check_out: formData.get('checkOut') || '',
    guests: formData.get('guests') || '',
    budget: formData.get('budget') || '',
    mood: formData.get('mood') || '',
    property_type: formData.get('propertyType') || '',
    room_type: formData.get('roomType') || '',
    minPrice: formData.get('minPrice') || '',
    maxPrice: formData.get('maxPrice') || '',
    minRating: formData.get('minRating') || '',
    amenities: formData.getAll('amenities') || []
  };

  loadHotels(searchParams);
  const resultsSection = document.getElementById('resultsSection');
  if (resultsSection) {
    resultsSection.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
}

function loadHotels(filters = {}) {
  const results = document.getElementById('results');
  const loading = document.getElementById('loading');
  const noResults = document.getElementById('no-results');
  const resultsMeta = document.getElementById('resultsMeta');

  // Show loading state
  results.innerHTML = '';
  loading.style.display = 'block';
  noResults.style.display = 'none';
  if (resultsMeta) {
    resultsMeta.textContent = 'Loading stays for you...';
  }

  fetch('/hotels', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(filters)
  })
  .then(res => res.json())
  .then(data => {
    loading.style.display = 'none';

    if (data.hotels && data.hotels.length > 0) {
      displayHotels(data.hotels);
      if (resultsMeta) {
        resultsMeta.textContent = `${data.hotels.length} stay${data.hotels.length === 1 ? '' : 's'} available`;
      }
    } else {
      noResults.style.display = 'block';
      if (resultsMeta) {
        resultsMeta.textContent = '0 stays matched your filters';
      }
    }
  })
  .catch(error => {
    loading.style.display = 'none';
    console.error('Error:', error);
    showError('Failed to load hotels. Please try again.');
  });
}

function displayHotels(hotels) {
  const results = document.getElementById('results');

  results.innerHTML = hotels.map(hotel => `
    <div class="hotel-card">
      <div class="hotel-image-container">
        <img src="${hotel.image}" alt="${hotel.name}" class="hotel-image" onerror="this.src='https://images.unsplash.com/photo-1564501049412-61c2a3083791?w=400&h=250&fit=crop&crop=center'">
        ${hotel.instant_book ? '<div class="instant-book-badge"><i class="fas fa-bolt"></i> Instant Book</div>' : ''}
        <div class="hotel-badges">
          ${hotel.is_superhost ? '<span class="superhost-badge"><i class="fas fa-star"></i> Superhost</span>' : ''}
          <span class="property-type-badge">${hotel.property_type} · ${hotel.room_type}</span>
        </div>
      </div>
      <div class="hotel-content">
        <div class="hotel-header">
          <h3 class="hotel-name">${hotel.name}</h3>
          <div class="hotel-rating">
            <i class="fas fa-star"></i>
            <span>${hotel.rating}</span>
            <span class="review-count">(${hotel.review_count || 0} reviews)</span>
          </div>
        </div>
        <p class="hotel-location"><i class="fas fa-map-marker-alt"></i> ${hotel.location}</p>
        <div class="hotel-details">
          <span class="guests-info"><i class="fas fa-users"></i> ${hotel.max_guests} guests</span>
          <span class="bedrooms-info"><i class="fas fa-bed"></i> ${hotel.bedrooms} bedrooms</span>
          <span class="bathrooms-info"><i class="fas fa-bath"></i> ${hotel.bathrooms} bathrooms</span>
        </div>
        <div class="host-info">
          <img src="${hotel.host_image}" alt="${hotel.host_name}" class="host-avatar" onerror="this.src='https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=32&h=32&fit=crop&crop=face'">
          <span class="host-name">Hosted by ${hotel.host_name}</span>
          ${hotel.is_superhost ? '<span class="superhost-indicator"><i class="fas fa-star"></i> Superhost</span>' : ''}
        </div>
        <p class="hotel-price">${hotel.price}</p>
        <div class="hotel-actions">
          <button class="btn btn-primary" onclick="viewHotelDetails('${hotel.id}')">
            <i class="fas fa-eye"></i> View Details
          </button>
          <button class="btn btn-secondary" onclick="openBookingModal('${hotel.id}', '${hotel.name}', '${hotel.price}', '${hotel.rating}')">
            <i class="fas fa-calendar-check"></i> Book Now
          </button>
          <button class="btn btn-outline" onclick="toggleCompare('${hotel.id}', '${hotel.name}')">
            <i class="fas fa-balance-scale"></i> Compare
          </button>
          ${currentUser ? `<button class="btn btn-outline" onclick="toggleFavorite('${hotel.id}')">
            <i class="fas fa-heart"></i> Favorite
          </button>` : ''}
        </div>
      </div>
    </div>
  `).join('');
}

function viewHotelDetails(hotelId) {
  fetch(`/hotel/${hotelId}`)
  .then(res => res.json())
  .then(data => {
    if (data.hotel) {
      currentHotelDetails = data.hotel;
      showHotelDetailsModal(data.hotel, data.reviews || []);
    }
  })
  .catch(error => {
    console.error('Error:', error);
    showError('Failed to load hotel details.');
  });
}

function showHotelDetailsModal(hotel, reviews = []) {
  const modal = document.getElementById('hotelModal');
  const content = document.getElementById('hotelModalBody');

  content.innerHTML = `
    <div class="hotel-details-header">
      <div class="hotel-images">
        <img src="${hotel.image}" alt="${hotel.name}" class="hotel-details-image">
        <div class="hotel-badges-modal">
          ${hotel.instant_book ? '<div class="instant-book-badge-modal"><i class="fas fa-bolt"></i> Instant Book</div>' : ''}
          ${hotel.is_superhost ? '<div class="superhost-badge-modal"><i class="fas fa-star"></i> Superhost</div>' : ''}
        </div>
      </div>
      <div class="hotel-details-info">
        <div class="property-header">
          <h2>${hotel.name}</h2>
          <div class="property-meta">
            <span class="property-type">${hotel.property_type} · ${hotel.room_type}</span>
            <div class="rating">
              <i class="fas fa-star"></i>
              <span>${hotel.rating}</span>
              <span class="review-count">(${hotel.review_count || 0} reviews)</span>
            </div>
          </div>
        </div>
        <p class="location"><i class="fas fa-map-marker-alt"></i> ${hotel.location}</p>
        <div class="property-details">
          <span><i class="fas fa-users"></i> ${hotel.max_guests} guests</span>
          <span><i class="fas fa-bed"></i> ${hotel.bedrooms} bedrooms</span>
          <span><i class="fas fa-bath"></i> ${hotel.bathrooms} bathrooms</span>
        </div>
        <div class="host-info-modal">
          <img src="${hotel.host_image}" alt="${hotel.host_name}" class="host-avatar-large" onerror="this.src='https://images.unsplash.com/photo-1472099645785-5658abf4ff4e?w=64&h=64&fit=crop&crop=face'">
          <div class="host-details">
            <h4>Hosted by ${hotel.host_name}</h4>
            <p>Host rating: ${hotel.host_rating} <i class="fas fa-star"></i></p>
            ${hotel.is_superhost ? '<p class="superhost-text"><i class="fas fa-star"></i> Superhost</p>' : ''}
          </div>
        </div>
        <p class="price">${hotel.price}</p>
        <div class="booking-actions">
          <button class="btn btn-primary btn-large" onclick="openBookingModal('${hotel.id}', '${hotel.name}', '${hotel.price}', '${hotel.rating}')">
            <i class="fas fa-calendar-check"></i> Reserve
          </button>
          <button class="btn btn-outline" onclick="toggleFavorite('${hotel.id}')">
            <i class="fas fa-heart"></i> Save
          </button>
        </div>
      </div>
    </div>
    <div class="hotel-details-body">
      <div class="description">
        <h3>About this place</h3>
        <p>${hotel.description || 'No description available.'}</p>
      </div>
      
      <div class="property-details-section">
        <h3>Property Details</h3>
        <div class="details-grid">
          <div class="detail-item">
            <i class="fas fa-home"></i>
            <span>${hotel.property_type}</span>
          </div>
          <div class="detail-item">
            <i class="fas fa-door-open"></i>
            <span>${hotel.room_type}</span>
          </div>
          <div class="detail-item">
            <i class="fas fa-users"></i>
            <span>Up to ${hotel.max_guests} guests</span>
          </div>
          <div class="detail-item">
            <i class="fas fa-bed"></i>
            <span>${hotel.bedrooms} bedrooms</span>
          </div>
          <div class="detail-item">
            <i class="fas fa-bath"></i>
            <span>${hotel.bathrooms} bathrooms</span>
          </div>
        </div>
      </div>
      
      <div class="house-rules">
        <h3>House Rules</h3>
        <div class="rules-list">
          ${hotel.house_rules && hotel.house_rules.length > 0 ? 
            hotel.house_rules.map(rule => `<div class="rule-item"><i class="fas fa-check-circle"></i> ${rule}</div>`).join('') : 
            '<p>No specific house rules listed.</p>'
          }
        </div>
        <div class="check-times">
          <p><i class="fas fa-clock"></i> Check-in: ${hotel.check_in_time}</p>
          <p><i class="fas fa-clock"></i> Check-out: ${hotel.check_out_time}</p>
        </div>
        <div class="cancellation-policy">
          <p><i class="fas fa-shield-alt"></i> Cancellation policy: ${hotel.cancellation_policy}</p>
        </div>
      </div>
      
      <div class="amenities">
        <h3>Amenities</h3>
        <div class="amenities-grid">
          ${hotel.amenities && hotel.amenities.length > 0 ? 
            hotel.amenities.map(amenity => `<span class="amenity-tag"><i class="fas fa-check"></i> ${amenity}</span>`).join('') : 
            'No amenities listed.'
          }
        </div>
      </div>
      
      <div class="reviews-section">
        <h3>Reviews</h3>
        <div id="reviewsList">
          ${reviews && reviews.length > 0 ?
            reviews.map(review => `
              <div class="review-item">
                <div class="review-header">
                  <strong>${review.username}</strong>
                  <div class="review-rating">
                    ${'★'.repeat(review.rating)}${'☆'.repeat(5-review.rating)}
                  </div>
                </div>
                <p class="review-comment">${review.comment}</p>
                <small class="review-date">${new Date(review.created_at).toLocaleDateString()}</small>
              </div>
            `).join('') :
            '<p>No reviews yet.</p>'
          }
        </div>
        ${currentUser ? `
          <button class="btn btn-primary" onclick="openReviewModal('${hotel.id}')">
            <i class="fas fa-star"></i> Write a Review
          </button>
        ` : '<p><a href="#" onclick="openModal(\'loginModal\')">Login</a> to write a review.</p>'}
      </div>
    </div>
  `;

  modal.style.display = 'flex';
  document.body.style.overflow = 'hidden';
}

function openBookingModal(hotelId, hotelName, hotelPrice, hotelRating) {
  currentHotelToBook = hotelId;

  const modal = document.getElementById('bookingModal');
  const hotelInfo = document.getElementById('bookingHotelInfo');

  // Extract price per night from the price string
  const priceMatch = hotelPrice.match(/\$(\d+)/);
  const pricePerNight = priceMatch ? parseInt(priceMatch[1]) : 0;

  hotelInfo.innerHTML = `
    <div class="hotel-summary-card">
      <img src="" alt="${hotelName}" class="booking-hotel-image" id="bookingHotelImage">
      <div class="hotel-summary-details">
        <h4>${hotelName}</h4>
        <div class="hotel-rating-summary">
          <i class="fas fa-star"></i>
          <span>${hotelRating}</span>
        </div>
        <p class="price-summary">${hotelPrice}</p>
      </div>
    </div>
  `;

  // Load hotel image
  fetch(`/hotel/${hotelId}`)
  .then(res => res.json())
  .then(data => {
    if (data.hotel) {
      document.getElementById('bookingHotelImage').src = data.hotel.image;
    }
  })
  .catch(error => console.error('Error loading hotel image:', error));

  modal.style.display = 'flex';
  document.body.style.overflow = 'hidden';

  // Set up date change listeners for price calculation
  const checkInInput = document.getElementById('bookingCheckIn');
  const checkOutInput = document.getElementById('bookingCheckOut');
  
  const updatePrice = () => {
    const checkIn = new Date(checkInInput.value);
    const checkOut = new Date(checkOutInput.value);
    
    if (checkIn && checkOut && checkOut > checkIn) {
      const nights = Math.ceil((checkOut - checkIn) / (1000 * 60 * 60 * 24));
      const subtotal = pricePerNight * nights;
      const serviceFee = Math.round(subtotal * 0.14); // 14% service fee
      const total = subtotal + serviceFee;
      
      document.getElementById('nightlyPrice').textContent = `$${pricePerNight} × ${nights} nights`;
      document.getElementById('subtotalPrice').textContent = `$${subtotal}`;
      document.getElementById('serviceFee').textContent = `$${serviceFee}`;
      document.getElementById('totalPrice').textContent = `$${total}`;
    }
  };
  
  checkInInput.addEventListener('change', updatePrice);
  checkOutInput.addEventListener('change', updatePrice);

  // Set minimum dates
  const tomorrow = new Date();
  tomorrow.setDate(tomorrow.getDate() + 1);
  checkInInput.min = tomorrow.toISOString().split('T')[0];
  
  const dayAfterTomorrow = new Date();
  dayAfterTomorrow.setDate(dayAfterTomorrow.getDate() + 2);
  checkOutInput.min = dayAfterTomorrow.toISOString().split('T')[0];
}

function openReviewModal(hotelId) {
  currentHotelToBook = hotelId;
  const modal = document.getElementById('reviewModal');
  modal.style.display = 'flex';
  document.body.style.overflow = 'hidden';
}

function closeModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) {
    modal.style.display = 'none';
    document.body.style.overflow = 'auto';

    // Reset forms
    const forms = modal.querySelectorAll('form');
    forms.forEach(form => form.reset());
  }
}

function handleLogin(e) {
  e.preventDefault();

  const username = document.getElementById('loginUsername').value.trim();
  const password = document.getElementById('loginPassword').value;

  if (!username || !password) {
    showError('Please fill in all fields');
    return;
  }

  fetch('/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, password })
  })
  .then(res => res.json())
  .then(data => {
    if (data.token) {
      localStorage.setItem('authToken', data.token);
      currentUser = data.user;
      updateUIForLoggedInUser();
      closeModal('loginModal');
      showSuccess('Logged in successfully!');
    } else {
      showError(data.message || 'Login failed');
    }
  })
  .catch(error => {
    console.error('Error:', error);
    showError('Login failed. Please try again.');
  });
}

function handleSignup(e) {
  e.preventDefault();

  const username = document.getElementById('signupUsername').value.trim();
  const email = document.getElementById('signupEmail').value.trim();
  const password = document.getElementById('signupPassword').value;

  if (!username || !email || !password) {
    showError('Please fill in all fields');
    return;
  }

  fetch('/signup', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ username, email, password })
  })
  .then(res => res.json())
  .then(data => {
    if (data.message) {
      showSuccess(data.message);
      closeModal('signupModal');
      openModal('loginModal');
    } else {
      showError(data.message || 'Signup failed');
    }
  })
  .catch(error => {
    console.error('Error:', error);
    showError('Signup failed. Please try again.');
  });
}

function handleBooking(e) {
  e.preventDefault();

  if (!currentUser) {
    showError('Please login to book a hotel');
    openModal('loginModal');
    return;
  }

  const checkInDate = document.getElementById('bookingCheckIn').value;
  const checkOutDate = document.getElementById('bookingCheckOut').value;
  const guests = document.getElementById('bookingGuests').value;

  if (!checkInDate || !checkOutDate) {
    showError('Please select your trip dates');
    return;
  }

  if (new Date(checkOutDate) <= new Date(checkInDate)) {
    showError('Check-out must be after check-in');
    return;
  }

  const submitBtn = e.target.querySelector('button[type="submit"]');
  const originalText = submitBtn.innerHTML;
  submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Booking...';
  submitBtn.disabled = true;

  fetch('/book', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${localStorage.getItem('authToken')}`
    },
    body: JSON.stringify({
      hotel_id: currentHotelToBook,
      check_in_date: checkInDate,
      check_out_date: checkOutDate,
      guests: guests
    })
  })
  .then(res => res.json())
  .then(data => {
    if (data.message) {
      showSuccess(data.message);
      closeModal('bookingModal');
    } else {
      showError(data.message || 'Booking failed');
    }
  })
  .catch(error => {
    console.error('Error:', error);
    showError('Booking failed. Please try again.');
  })
  .finally(() => {
    submitBtn.innerHTML = originalText;
    submitBtn.disabled = false;
  });
}

function handleReviewSubmit(e) {
  e.preventDefault();

  const rating = document.querySelector('input[name="rating"]:checked');
  const comment = document.getElementById('reviewComment').value.trim();

  if (!rating || !comment) {
    showError('Please fill in all fields');
    return;
  }

  fetch('/reviews', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${localStorage.getItem('authToken')}`
    },
    body: JSON.stringify({
      hotel_id: currentHotelToBook,
      rating: parseInt(rating.value),
      comment: comment
    })
  })
  .then(res => res.json())
  .then(data => {
    if (data.message) {
      showSuccess(data.message);
      closeModal('reviewModal');
      // Refresh hotel details if modal is open
      if (currentHotelDetails) {
        viewHotelDetails(currentHotelDetails.id);
      }
    } else {
      showError(data.message || 'Failed to submit review');
    }
  })
  .catch(error => {
    console.error('Error:', error);
    showError('Failed to submit review. Please try again.');
  });
}

function toggleFavorite(hotelId) {
  if (!currentUser) {
    showError('Please login to add favorites');
    openModal('loginModal');
    return;
  }

  fetch('/favorites', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${localStorage.getItem('authToken')}`
    },
    body: JSON.stringify({ hotel_id: hotelId })
  })
  .then(res => res.json())
  .then(data => {
    if (data.message) {
      showSuccess(data.message);
    } else {
      showError(data.message || 'Failed to update favorites');
    }
  })
  .catch(error => {
    console.error('Error:', error);
    showError('Failed to update favorites. Please try again.');
  });
}

function openModal(modalId) {
  const modal = document.getElementById(modalId);
  if (modal) {
    modal.style.display = 'flex';
    document.body.style.overflow = 'hidden';
  }
}

function logout() {
  localStorage.removeItem('authToken');
  currentUser = null;
  location.reload();
}

function showProfile() {
  if (!currentUser) return;

  fetch('/profile', {
    headers: { 'Authorization': `Bearer ${localStorage.getItem('authToken')}` }
  })
  .then(res => res.json())
  .then(data => {
    const modal = document.getElementById('profileModal');
    const content = document.getElementById('profileContent');

    content.innerHTML = `
      <div class="profile-info">
        <h3>Profile Information</h3>
        <p><strong>Username:</strong> ${data.user.username}</p>
        <p><strong>Email:</strong> ${data.user.email}</p>
        <p><strong>Member since:</strong> ${new Date(data.user.created_at).toLocaleDateString()}</p>
      </div>
      <div class="booking-history">
        <h3>Recent Bookings</h3>
        ${data.bookings && data.bookings.length > 0 ?
          data.bookings.map(booking => `
            <div class="booking-item">
              <h4>${booking.hotel_name}</h4>
              <p>Check-in: ${new Date(booking.check_in_date).toLocaleDateString()}</p>
              <p>Guests: ${booking.guests}</p>
              <p>Status: ${booking.status}</p>
            </div>
          `).join('') :
          '<p>No bookings yet.</p>'
        }
      </div>
    `;

    modal.style.display = 'flex';
    document.body.style.overflow = 'hidden';
  })
  .catch(error => {
    console.error('Error:', error);
    showError('Failed to load profile.');
  });
}

function showFavorites() {
  if (!currentUser) return;

  fetch('/favorites', {
    headers: { 'Authorization': `Bearer ${localStorage.getItem('authToken')}` }
  })
  .then(res => res.json())
  .then(data => {
    const modal = document.getElementById('favoritesModal');
    const content = document.getElementById('favoritesContent');

    content.innerHTML = `
      <h3>Your Favorite Hotels</h3>
      ${data.favorites && data.favorites.length > 0 ?
        data.favorites.map(hotel => `
          <div class="favorite-item">
            <img src="${hotel.image}" alt="${hotel.name}" class="favorite-image">
            <div class="favorite-info">
              <h4>${hotel.name}</h4>
              <p>${hotel.location}</p>
              <p>${hotel.price}</p>
              <div class="rating">
                <i class="fas fa-star"></i>
                <span>${hotel.rating}</span>
              </div>
            </div>
            <button class="btn btn-primary" onclick="viewHotelDetails('${hotel.id}')">View Details</button>
          </div>
        `).join('') :
        '<p>No favorite hotels yet.</p>'
      }
    `;

    modal.style.display = 'flex';
    document.body.style.overflow = 'hidden';
  })
  .catch(error => {
    console.error('Error:', error);
    showError('Failed to load favorites.');
  });
}

function showPreferences() {
  if (!currentUser) return;

  // Load current preferences
  fetch('/preferences', {
    headers: { 'Authorization': `Bearer ${localStorage.getItem('authToken')}` }
  })
  .then(res => res.json())
  .then(data => {
    const form = document.getElementById('preferencesForm');
    
    // Populate form with current preferences
    if (data.preferences) {
      const prefs = data.preferences;
      form.preferredBudget.value = prefs.budget || '';
      form.preferredRating.value = prefs.rating || '';
      
      // Set checkboxes for moods
      if (prefs.moods) {
        const moodCheckboxes = form.querySelectorAll('input[name="preferredMoods"]');
        moodCheckboxes.forEach(cb => {
          cb.checked = prefs.moods.includes(cb.value);
        });
      }
      
      // Set checkboxes for amenities
      if (prefs.amenities) {
        const amenityCheckboxes = form.querySelectorAll('input[name="preferredAmenities"]');
        amenityCheckboxes.forEach(cb => {
          cb.checked = prefs.amenities.includes(cb.value);
        });
      }
    }
    
    openModal('preferencesModal');
  })
  .catch(error => {
    console.error('Error:', error);
    // If no preferences exist yet, just open the modal with empty form
    openModal('preferencesModal');
  });
}

function savePreferences(e) {
  e.preventDefault();
  
  const formData = new FormData(e.target);
  const preferences = {
    budget: formData.get('preferredBudget') || null,
    rating: formData.get('preferredRating') || null,
    moods: formData.getAll('preferredMoods') || [],
    amenities: formData.getAll('preferredAmenities') || []
  };

  fetch('/preferences', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': `Bearer ${localStorage.getItem('authToken')}`
    },
    body: JSON.stringify(preferences)
  })
  .then(res => res.json())
  .then(data => {
    if (data.success) {
      showToast('Preferences saved successfully!', 'success');
      closeModal('preferencesModal');
    } else {
      showError('Failed to save preferences.');
    }
  })
  .catch(error => {
    console.error('Error:', error);
    showError('Failed to save preferences.');
  });
}

function showSuccess(message) {
  showNotification(message, 'success');
}

function showError(message) {
  showNotification(message, 'error');
}

function showToast(message, type) {
  showNotification(message, type === 'success' ? 'success' : 'error');
}

function showNotification(message, type) {
  // Remove existing notifications
  const existingNotifications = document.querySelectorAll('.notification');
  existingNotifications.forEach(notification => notification.remove());

  // Create notification
  const notification = document.createElement('div');
  notification.className = `notification ${type}`;
  notification.innerHTML = `
    <i class="fas ${type === 'success' ? 'fa-check-circle' : 'fa-exclamation-circle'}"></i>
    <span>${message}</span>
  `;

  // Add to page
  document.body.appendChild(notification);

  // Show notification
  setTimeout(() => notification.classList.add('show'), 100);

  // Hide after 3 seconds
  setTimeout(() => {
    notification.classList.remove('show');
    setTimeout(() => notification.remove(), 300);
  }, 3000);
}

// Add notification styles dynamically
const notificationStyles = `
  .notification {
    position: fixed;
    top: 90px;
    right: 20px;
    background: white;
    border-radius: 8px;
    padding: 16px 20px;
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
    display: flex;
    align-items: center;
    gap: 12px;
    z-index: 3000;
    transform: translateX(100%);
    transition: transform 0.3s ease;
    border-left: 4px solid;
  }

  .notification.success {
    border-left-color: #48bb78;
  }

  .notification.success i {
    color: #48bb78;
  }

  .notification.error {
    border-left-color: #f56565;
  }

  .notification.error i {
    color: #f56565;
  }

  .notification.show {
    transform: translateX(0);
  }

  @media (max-width: 480px) {
    .notification {
      left: 20px;
      right: 20px;
    }
  }
`;

const styleSheet = document.createElement('style');
styleSheet.textContent = notificationStyles;
document.head.appendChild(styleSheet);
