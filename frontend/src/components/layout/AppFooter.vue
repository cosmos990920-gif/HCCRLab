<template>
  <footer class="app-footer">
    <div class="footer-container">
      <div class="footer-content">
        <!-- Left Section: Branding and Info -->
        <div class="footer-section">
          <div class="footer-brand">
            <img 
              src="/cardiff-logo.png" 
              alt="Cardiff University" 
              class="footer-logo"
            />
          </div>
          <p class="footer-description">
            Robot Warehouse Management System for Cardiff University HCC & Robotics Lab
          </p>
          <div class="footer-contact">
            <p>School of Computer Science & Informatics</p>
            <p>Cardiff University, Queen's Buildings</p>
            <p>5 The Parade, Cardiff CF24 3AA</p>
          </div>
        </div>

        <!-- Middle Section: Quick Links -->
        <div class="footer-section">
          <h3 class="footer-title">Quick Links</h3>
          <ul class="footer-links">
            <li><router-link to="/" class="footer-link">Home</router-link></li>
            <li><router-link to="/devices" class="footer-link">Browse Equipment</router-link></li>
            <li><router-link to="/my-reservations" class="footer-link">My Bookings</router-link></li>
            <li><router-link to="/feedback" class="footer-link">Report Issue</router-link></li>
          </ul>
        </div>

        <!-- Right Section: System Status and Support -->
        <div class="footer-section">
          <h3 class="footer-title">System Status</h3>
          <div class="status-indicators">
            <div class="status-item">
              <span class="status-dot status-online"></span>
              <span class="status-label">API Server</span>
              <span class="status-value">Online</span>
            </div>
            <div class="status-item">
              <span class="status-dot status-online"></span>
              <span class="status-label">Database</span>
              <span class="status-value">Connected</span>
            </div>
            <div class="status-item">
              <span class="status-dot status-warning"></span>
              <span class="status-label">Notifications</span>
              <span class="status-value">Delayed</span>
            </div>
          </div>
          
          <div class="support-info">
            <h4 class="support-title">Need Help?</h4>
            <p class="support-text">
              Contact IT Support: 
              <a href="mailto:support@cardiff.ac.uk" class="support-link">support@cardiff.ac.uk</a>
            </p>
          </div>
        </div>
      </div>

      <!-- Bottom Bar -->
      <div class="footer-bottom">
        <div class="footer-bottom-content">
          <div class="copyright">
            <p>&copy; {{ currentYear }} Cardiff University. All rights reserved.</p>
          </div>
          
          <div class="footer-meta">
            <span class="version">Version {{ appVersion }}</span>
            <span class="separator">•</span>
            <span class="last-updated">Last updated: {{ lastUpdated }}</span>
            <span class="separator">•</span>
            <a href="#" class="footer-link" @click="showPrivacyPolicy">Privacy Policy</a>
            <span class="separator">•</span>
            <a href="#" class="footer-link" @click="showTerms">Terms of Use</a>
          </div>
        </div>
      </div>
    </div>
  </footer>
</template>

<script>
export default {
  name: 'AppFooter',
  data() {
    return {
      appVersion: '1.0.0',
      lastUpdated: 'Jan 2025'
    }
  },
  computed: {
    currentYear() {
      return new Date().getFullYear()
    }
  },
  methods: {
    showPrivacyPolicy() {
      // Implement privacy policy modal or navigation
      console.log('Show privacy policy')
    },
    showTerms() {
      // Implement terms of use modal or navigation
      console.log('Show terms of use')
    }
  }
}
</script>

<style scoped>
.app-footer {
  background: var(--cardiff-gray-900);
  color: var(--text-inverse);
  margin-top: auto;
}

.footer-container {
  max-width: 1200px;
  margin: 0 auto;
}

.footer-content {
  display: grid;
  grid-template-columns: 2fr 1fr 1fr;
  gap: 3rem;
  padding: 3rem 1rem 2rem;
}

.footer-section {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

/* Branding Section */
.footer-brand {
  margin-bottom: 1rem;
}

.footer-logo {
  height: 2rem;
  width: auto;
  filter: brightness(0) invert(1); /* Make logo white */
}

.footer-description {
  color: #d1d5db;
  font-size: 0.875rem;
  line-height: 1.5;
  margin: 0;
}

.footer-contact {
  font-size: 0.75rem;
  color: #9ca3af;
  line-height: 1.4;
}

.footer-contact p {
  margin: 0.25rem 0;
}

/* Links Section */
.footer-title {
  font-family: var(--cardiff-font-heading);
  font-weight: 700;
  font-size: 1rem;
  color: white;
  margin: 0 0 1rem 0;
}

.footer-links {
  list-style: none;
  padding: 0;
  margin: 0;
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.footer-link {
  color: #d1d5db;
  text-decoration: none;
  font-size: 0.875rem;
  transition: color 0.2s ease;
}

.footer-link:hover {
  color: white;
}

/* Status Section */
.status-indicators {
  display: flex;
  flex-direction: column;
  gap: 0.75rem;
  margin-bottom: 1.5rem;
}

.status-item {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.75rem;
}

.status-dot {
  width: 0.5rem;
  height: 0.5rem;
  border-radius: 50%;
  flex-shrink: 0;
}

.status-online {
  background: #10b981;
}

.status-warning {
  background: #f59e0b;
}

.status-error {
  background: #ef4444;
}

.status-label {
  color: #d1d5db;
  min-width: 4rem;
}

.status-value {
  color: #9ca3af;
  font-weight: 500;
}

/* Support Section */
.support-info {
  padding-top: 1rem;
  border-top: 1px solid #374151;
}

.support-title {
  font-size: 0.875rem;
  font-weight: 600;
  color: white;
  margin: 0 0 0.5rem 0;
}

.support-text {
  font-size: 0.75rem;
  color: #d1d5db;
  margin: 0;
  line-height: 1.4;
}

.support-link {
  color: var(--cardiff-red);
  text-decoration: none;
}

.support-link:hover {
  text-decoration: underline;
}

/* Bottom Bar */
.footer-bottom {
  border-top: 1px solid #374151;
  padding: 1.5rem 1rem;
}

.footer-bottom-content {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 1rem;
}

.copyright p {
  margin: 0;
  font-size: 0.75rem;
  color: #9ca3af;
}

.footer-meta {
  display: flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.75rem;
  color: #9ca3af;
}

.separator {
  color: #6b7280;
}

.version,
.last-updated {
  color: #9ca3af;
}

/* Responsive Design */
@media (max-width: 1024px) {
  .footer-content {
    grid-template-columns: 1fr 1fr;
    gap: 2rem;
  }
  
  .footer-section:first-child {
    grid-column: 1 / -1;
  }
}

@media (max-width: 768px) {
  .footer-content {
    grid-template-columns: 1fr;
    gap: 2rem;
    padding: 2rem 1rem 1.5rem;
  }
  
  .footer-section:first-child {
    grid-column: 1;
  }
  
  .footer-bottom-content {
    flex-direction: column;
    text-align: center;
    gap: 0.75rem;
  }
  
  .footer-meta {
    flex-wrap: wrap;
    justify-content: center;
  }
}

@media (max-width: 480px) {
  .footer-content {
    padding: 1.5rem 0.5rem 1rem;
  }
  
  .footer-bottom {
    padding: 1rem 0.5rem;
  }
  
  .footer-meta {
    font-size: 0.6875rem;
  }
}

/* Dark mode adjustments */
@media (prefers-color-scheme: dark) {
  .footer-logo {
    filter: brightness(0) invert(1);
  }
}

/* Print styles */
@media print {
  .app-footer {
    display: none;
  }
}
</style>