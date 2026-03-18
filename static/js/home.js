// Background slideshow functionality
let currentSlide = 0;
const slides = document.querySelectorAll('.slide');
const totalSlides = slides.length;

function showSlide(index) {
  slides.forEach((slide, i) => {
    slide.classList.toggle('active', i === index);
  });
}

function nextSlide() {
  currentSlide = (currentSlide + 1) % totalSlides;
  showSlide(currentSlide);
}

// Start slideshow
setInterval(nextSlide, 5000); // Change slide every 5 seconds

// ================= TRUST TOGGLE =================
const beneficiaryBtn = document.getElementById("beneficiaryBtn");
const donorBtn = document.getElementById("donorBtn");

const beneficiaryCards = document.getElementById("beneficiaryCards");
const donorCards = document.getElementById("donorCards");

beneficiaryBtn.addEventListener("click", () => {
  beneficiaryBtn.classList.add("active");
  donorBtn.classList.remove("active");

  beneficiaryCards.classList.remove("d-none");
  donorCards.classList.add("d-none");
});

donorBtn.addEventListener("click", () => {
  donorBtn.classList.add("active");
  beneficiaryBtn.classList.remove("active");

  donorCards.classList.remove("d-none");
  beneficiaryCards.classList.add("d-none");
});

// ================= DONATION MODAL =================
const donationBoxes = document.querySelectorAll(".donation-click");
const donationModalEl = document.getElementById("donationModal");

const donationModal = new bootstrap.Modal(donationModalEl);
const donationTitle = document.getElementById("donationTitle");
const donationDesc = document.getElementById("donationDesc");

donationBoxes.forEach((box) => {
  box.addEventListener("click", () => {
    donationTitle.textContent = box.getAttribute("data-title");
    donationDesc.textContent = box.getAttribute("data-desc");

    donationModal.show();
  });
});
