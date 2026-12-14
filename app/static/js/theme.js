/* Theme JS for ShopPilot Management */
(function() {
  'use strict';
  
  const html = document.documentElement;
  const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
  const savedTheme = localStorage.getItem('theme');
  
  // Initialize theme
  function initTheme() {
    if (savedTheme) {
      html.setAttribute('data-theme', savedTheme);
    } else if (prefersDark) {
      html.setAttribute('data-theme', 'dark');
    }
  }
  
  // Theme toggle
  function toggleTheme() {
    const currentTheme = html.getAttribute('data-theme');
    const newTheme = currentTheme === 'dark' ? 'light' : 'dark';
    html.setAttribute('data-theme', newTheme);
    localStorage.setItem('theme', newTheme);
  }
  
  // Expose functions globally
  window.theme = {
    init: initTheme,
    toggle: toggleTheme,
    getCurrentTheme: function() {
      return html.getAttribute('data-theme');
    }
  };
  
  // Initialize on DOMContentLoaded
  document.addEventListener('DOMContentLoaded', initTheme);
})();