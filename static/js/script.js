let allProducts = [];
let currentPage = 0;
const itemsPerPage = 9;

document.addEventListener("DOMContentLoaded", async () => {
  updateNavbar();
  updateCartCount();

  const grid = document.getElementById("products-grid");
  if (grid) {
    grid.innerHTML =
      '<div class="col-12 text-center text-white"><h3>Loading Products...</h3></div>';
    await fetchProducts();
    renderProducts();
  }

  if (document.getElementById("cart-items")) {
    renderCart();
    loadRecommendations();
  }
});

async function fetchProducts() {
  try {
    const response = await fetch("/api/products");
    allProducts = await response.json();
  } catch (e) {
    console.error("Fetch error:", e);
  }
}

function renderProducts() {
  const grid = document.getElementById("products-grid");
  const pageNumDisplay = document.getElementById("page-number");

  if (!grid || allProducts.length === 0) return;

  if (pageNumDisplay) {
    pageNumDisplay.innerText = currentPage + 1;
  }

  grid.innerHTML = "";
  const start = currentPage * itemsPerPage;
  const end = start + itemsPerPage;
  const items = allProducts.slice(start, end);

  items.forEach((item) => {
    grid.innerHTML += `
            <div class="col product-fade">
                <div class="card h-100 shadow-sm border-0 rounded-4">
                    <div class="card-body text-center">
                        <span class="badge bg-light text-primary mb-2">${item.category}</span>
                        <h5 class="card-title text-dark">Product #${item.product_id}</h5>
                        <p class="text-muted small">Category: ${item.category}</p>
                        <h4 class="fw-bold text-primary">$${item.price}</h4>
                    </div>
                    <div class="card-footer bg-transparent border-0 pb-3">
                        <button onclick="addToCart(${item.product_id}, 'Product ${item.product_id}', ${item.price})" 
                                class="btn btn-outline-primary w-100 rounded-pill">Add to Cart</button>
                    </div>
                </div>
            </div>`;
  });

  const prevBtn = document.getElementById("prev-btn");
  if (prevBtn) {
    prevBtn.disabled = currentPage === 0;
    prevBtn.style.opacity = currentPage === 0 ? "0.5" : "1";
  }
}

function nextPage() {
  if ((currentPage + 1) * itemsPerPage < allProducts.length) {
    currentPage++;
    renderProducts();
    window.scrollTo({ top: 0, behavior: "smooth" });
  } else {
    currentPage = 0;
    renderProducts();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }
}
function prevPage() {
  if (currentPage > 0) {
    currentPage--;
    renderProducts();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }
}

function updateNavbar() {
  const userSection = document.getElementById("user-section");
  const userId = localStorage.getItem("user_id");
  if (userId) {
    userSection.innerHTML = `
            <span class="navbar-text text-white me-3">User ID: ${userId}</span>
            <button onclick="logout()" class="btn btn-sm btn-outline-light rounded-pill">Logout</button>`;
  } else {
    userSection.innerHTML = `<button onclick="login()" class="btn btn-primary btn-sm rounded-pill">Sign In</button>`;
  }
}

function login() {
  const id = prompt("Please enter your User ID:");
  if (id) {
    localStorage.setItem("user_id", id);
    location.reload();
  }
}

function logout() {
  localStorage.removeItem("user_id");
  location.reload();
}

let cart = JSON.parse(localStorage.getItem("cart")) || [];
function addToCart(id, name, price) {
  cart.push({ id, name, price });
  localStorage.setItem("cart", JSON.stringify(cart));
  updateCartCount();
  alert("Added to cart!");
}

function updateCartCount() {
  const el = document.getElementById("cart-count");
  if (el) el.innerText = cart.length;
}

function renderCart() {
  const container = document.getElementById("cart-items");
  const totalEl = document.getElementById("cart-total");
  if (!container) return;

  if (cart.length === 0) {
    container.innerHTML = '<p class="text-center my-4">Your cart is empty.</p>';
    return;
  }

  let html =
    '<table class="table align-middle"><thead><tr><th>Item</th><th>Price</th><th>Action</th></tr></thead><tbody>';
  let total = 0;
  cart.forEach((item, index) => {
    total += item.price;
    html += `<tr><td>${item.name}</td><td>$${item.price}</td>
                 <td><button onclick="removeFromCart(${index})" class="btn btn-sm btn-link text-danger">Remove</button></td></tr>`;
  });
  container.innerHTML = html + "</tbody></table>";
  totalEl.innerText = total.toFixed(2);
}

function removeFromCart(index) {
  cart.splice(index, 1);
  localStorage.setItem("cart", JSON.stringify(cart));
  renderCart();
  updateCartCount();
}

async function loadRecommendations() {
  const container = document.getElementById("recommendations-container");
  const userId = localStorage.getItem("user_id");
  if (!container || !userId) return;

  try {
    const response = await fetch(`/api/recommendations/${userId}?top_k=3`);
    const data = await response.json();
    if (data.success) {
      let html = "";
      data.recommendations.forEach((r) => {
        html += `
                <div class="p-3 border rounded-3 mb-3 bg-light product-fade">
                    <small class="text-primary">${r.category}</small>
                    <h6 class="mb-1">Product #${r.product_id}</h6>
                    <div class="d-flex justify-content-between align-items-center">
                        <span class="fw-bold">$${r.price}</span>
                        <button onclick="addToCart(${r.product_id}, 'Product ${r.product_id}', ${r.price})" 
                                class="btn btn-sm btn-primary">Add</button>
                    </div>
                </div>`;
      });
      container.innerHTML = html;
    }
  } catch (e) {
    console.error(e);
  }
}
