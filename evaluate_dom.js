const el = document.querySelector('.setup-card');
if (el) {
  const rect = el.getBoundingClientRect();
  console.log('Setup card rect:', rect);
  console.log('Setup card display:', window.getComputedStyle(el).display);
  console.log('Setup card visibility:', window.getComputedStyle(el).visibility);
  console.log('Setup card opacity:', window.getComputedStyle(el).opacity);
  console.log('Setup card html:', el.innerHTML);
} else {
  console.log('No setup card found');
}
