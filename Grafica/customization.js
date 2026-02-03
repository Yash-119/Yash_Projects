// Get references
const canvas = document.getElementById('customization-canvas');
const ctx = canvas.getContext('2d');
const productUpload = document.getElementById('product-upload');
const addTextBtn = document.getElementById('add-text');
const addLogoBtn = document.getElementById('add-logo');
const saveDesignBtn = document.getElementById('save-design');

// Set canvas size
canvas.width = 400;
canvas.height = 400;

// Image upload handler
productUpload.addEventListener('change', (event) => {
  const file = event.target.files[0];
  const reader = new FileReader();
  reader.onload = () => {
    const img = new Image();
    img.src = reader.result;
    img.onload = () => {
      ctx.clearRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
    };
  };
  reader.readAsDataURL(file);
});

// Add text to canvas
addTextBtn.addEventListener('click', () => {
  const text = prompt('Enter your text:');
  if (text) {
    ctx.font = '20px Arial';
    ctx.fillStyle = '#000';
    ctx.fillText(text, 50, 50);
  }
});

// Add logo to canvas
addLogoBtn.addEventListener('click', () => {
  const logoUrl = prompt('Enter logo URL:');
  if (logoUrl) {
    const logo = new Image();
    logo.src = logoUrl;
    logo.onload = () => {
      ctx.drawImage(logo, 100, 100, 100, 100);
    };
  }
});

// Save design as an image
saveDesignBtn.addEventListener('click', () => {
  const link = document.createElement('a');
  link.download = 'custom-design.png';
  link.href = canvas.toDataURL();
  link.click();
});
