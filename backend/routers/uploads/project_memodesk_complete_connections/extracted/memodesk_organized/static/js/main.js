/* ═══════════════════════════════════════
   MemoDesk — main.js
   ═══════════════════════════════════════ */

document.addEventListener('DOMContentLoaded', () => {

  // ── Sidebar Toggle (mobile) ─────────────────────────
  const sidebar       = document.getElementById('sidebar');
  const sidebarToggle = document.getElementById('sidebarToggle');

  if (sidebarToggle && sidebar) {
    sidebarToggle.addEventListener('click', () => {
      sidebar.classList.toggle('open');
    });
  }

  // Close sidebar on outside click (mobile)
  document.addEventListener('click', (e) => {
    if (sidebar && sidebar.classList.contains('open')) {
      if (!sidebar.contains(e.target) && e.target !== sidebarToggle) {
        sidebar.classList.remove('open');
      }
    }
  });

  // ── Set today's date as default in date inputs ──────
  const dateInputs = document.querySelectorAll('input[type="date"]');
  dateInputs.forEach(input => {
    if (!input.value) {
      input.value = new Date().toISOString().split('T')[0];
    }
  });

  // ── Auto-dismiss flash alerts after 4s ─────────────
  document.querySelectorAll('.alert').forEach(alert => {
    setTimeout(() => {
      const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
      if (bsAlert) bsAlert.close();
    }, 4000);
  });

  // ── Form Validation ─────────────────────────────────
  const memoForm = document.getElementById('memoForm');
  if (memoForm) {
    memoForm.addEventListener('submit', (e) => {
      let valid = true;
      memoForm.querySelectorAll('[required]').forEach(field => {
        if (!field.value.trim()) {
          field.classList.add('is-invalid');
          valid = false;
        } else {
          field.classList.remove('is-invalid');
        }
      });
      if (!valid) {
        e.preventDefault();
        showToast('Please fill in all required fields.', 'danger');
        // Scroll to first invalid field
        const firstInvalid = memoForm.querySelector('.is-invalid');
        if (firstInvalid) firstInvalid.scrollIntoView({ behavior: 'smooth', block: 'center' });
      }
    });

    // Live validation on input
    memoForm.querySelectorAll('[required]').forEach(field => {
      field.addEventListener('input', () => {
        if (field.value.trim()) {
          field.classList.remove('is-invalid');
        }
      });
    });
  }

  // ── Confirm Delete ───────────────────────────────────
  window.confirmDelete = () => {
    return confirm('Are you sure you want to delete this memo? This cannot be undone.');
  };

  // ── Toast Notifications ──────────────────────────────
  window.showToast = (message, type = 'info') => {
    const icons = { success: 'check-circle-fill', danger: 'x-circle-fill', info: 'info-circle-fill', warning: 'exclamation-triangle-fill' };
    const colors = { success: '#16a34a', danger: '#dc2626', info: '#0284c7', warning: '#d97706' };

    const container = getOrCreateToastContainer();
    const toastEl = document.createElement('div');
    toastEl.className = 'toast align-items-center border-0 text-white show';
    toastEl.style.cssText = `background:${colors[type]};border-radius:10px;`;
    toastEl.innerHTML = `
      <div class="d-flex">
        <div class="toast-body">
          <i class="bi bi-${icons[type]} me-2"></i>${message}
        </div>
        <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
      </div>`;
    container.appendChild(toastEl);
    setTimeout(() => toastEl.remove(), 4500);
  };

  function getOrCreateToastContainer() {
    let c = document.getElementById('toastContainer');
    if (!c) {
      c = document.createElement('div');
      c.id = 'toastContainer';
      c.style.cssText = 'position:fixed;bottom:24px;right:24px;z-index:9999;display:flex;flex-direction:column;gap:8px;';
      document.body.appendChild(c);
    }
    return c;
  }

  // ── Stats counter animation ──────────────────────────
  document.querySelectorAll('.stat-value').forEach(el => {
    const target = parseInt(el.textContent, 10);
    if (isNaN(target) || target === 0) return;
    let current = 0;
    const step = Math.max(1, Math.floor(target / 20));
    const timer = setInterval(() => {
      current = Math.min(current + step, target);
      el.textContent = current;
      if (current >= target) clearInterval(timer);
    }, 40);
  });

});
