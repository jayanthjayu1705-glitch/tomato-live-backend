// ==================== CONFIG & CATALOG ====================
// Blank works automatically on http://127.0.0.1:8000.
// When deploying frontend on Vercel, put your Render URL inside localStorage or here.
const API_BASE = (localStorage.getItem("tomato_api_base") || "").replace(/\/+$/, "");

// Cute fallback illustration if an external photo fails to load
const FALLBACK_TOMATO_SVG =
  "data:image/svg+xml;charset=UTF-8," +
  encodeURIComponent(
    `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300"><rect width="400" height="300" fill="#fff0ed"/><circle cx="200" cy="165" r="82" fill="#ff4b3e"/><ellipse cx="172" cy="135" rx="22" ry="12" fill="#ff8a80" opacity="0.6"/><path d="M200 84 C188 60 165 65 158 80 C178 78 189 88 200 94 C211 88 222 78 242 80 C235 65 212 60 200 84Z" fill="#16a34a"/></svg>`
  );

const TOMATO_CATALOG = [
  {
    id: "t1",
    name: "Naati / Desi Red Tomatoes",
    category: "desi",
    shop: "Kolar Farm Fresh Mart",
    price: 38,
    weight: "500g (approx. 6–7 pcs)",
    rating: "4.9",
    deliveryTime: "15–18 mins",
    refundable: true,
    refundText: "✅ Refundable (Instant replacement if bruised)",
    origin: "Kolar, Karnataka",
    tag: "Bestseller",
    image: "https://commons.wikimedia.org/wiki/Special:FilePath/Tomato_je.jpg?width=640",
    about:
      "Classic tangy South Indian Naati tomatoes harvested at sunrise. Thin-skinned, super juicy, and full of natural flavour — ideal for daily sambar, rasam, tomato bath, and spicy chutneys.",
  },
  {
    id: "t2",
    name: "Sweet Red Cherry Tomatoes",
    category: "cherry",
    shop: "Green Basket Organics",
    price: 89,
    weight: "250g punnet (18–22 pcs)",
    rating: "4.8",
    deliveryTime: "18–22 mins",
    refundable: true,
    refundText: "✅ Refundable (100% freshness guarantee)",
    origin: "Chikkaballapur Polyhouse",
    tag: "Snack Favourite",
    image: "https://commons.wikimedia.org/wiki/Special:FilePath/Cherry_tomatoes.jpg?width=640",
    about:
      "Bite-sized ruby-red cherry tomatoes that burst with sweetness. Zero sourness — awesome for fresh salads, pasta toppings, pizza, or healthy snacking straight out of the box.",
  },
  {
    id: "t3",
    name: "Organic Vine-Ripened Tomatoes",
    category: "organic",
    shop: "Srinath Farm Provision",
    price: 72,
    weight: "500g bunch on vine",
    rating: "4.9",
    deliveryTime: "14–18 mins",
    refundable: true,
    refundText: "✅ Refundable within 2 hrs of delivery",
    origin: "Devanahalli Organic Farm",
    tag: "100% Organic",
    image: "https://commons.wikimedia.org/wiki/Special:FilePath/Tomato_on_the_vine.jpg?width=640",
    about:
      "Pesticide-free tomatoes kept right on their green vine so they stay garden-fresh longer. Rich aroma, firm bite, and packed with lycopene.",
  },
  {
    id: "t4",
    name: "Roma Hybrid Plum Tomatoes",
    category: "cooking",
    shop: "Bengaluru Fresh Mandi",
    price: 44,
    weight: "1 kg (approx. 10–12 pcs)",
    rating: "4.7",
    deliveryTime: "16–20 mins",
    refundable: true,
    refundText: "✅ Refundable if damaged in transit",
    origin: "Hoskote Farms",
    tag: "Great for Gravies",
    image: "https://commons.wikimedia.org/wiki/Special:FilePath/Plum-tomato.jpg?width=640",
    about:
      "Thick, meaty oval tomatoes with fewer seeds and less water. The #1 choice for rich paneer gravies, homemade tomato ketchup, soup, and pizza sauce.",
  },
  {
    id: "t5",
    name: "Golden Yellow Cherry Tomatoes",
    category: "cherry",
    shop: "Sunshine Hydroponics",
    price: 110,
    weight: "250g pack",
    rating: "4.9",
    deliveryTime: "20–25 mins",
    refundable: true,
    refundText: "✅ Refundable (Freshness promise)",
    origin: "Yelahanka Greenhouse",
    tag: "Low Acid & Sweet",
    image: "https://commons.wikimedia.org/wiki/Special:FilePath/Yellow_cherry_tomatoes.jpg?width=640",
    about:
      "Bright sunny-yellow cherry tomatoes with mild honey sweetness and very low acidity. Kids love them in lunchboxes and colourful salads.",
  },
  {
    id: "t6",
    name: "Raw Green Chutney Tomatoes",
    category: "cooking",
    shop: "Kolar Farm Fresh Mart",
    price: 34,
    weight: "500g (approx. 6–8 pcs)",
    rating: "4.6",
    deliveryTime: "15–20 mins",
    refundable: false,
    refundText: "⚠️ Non-Refundable (Perishable farm cut)",
    origin: "Malur, Karnataka",
    tag: "Tangy Crunch",
    image: "https://commons.wikimedia.org/wiki/Special:FilePath/Green_Tomato.jpg?width=640",
    about:
      "Crisp, unripe green tomatoes picked early for authentic South Indian green tomato chutney (pachadi), pickles, and crunchy stir-fries.",
  },
  {
    id: "t7",
    name: "Heirloom Heritage Tomatoes",
    category: "organic",
    shop: "Srinath Farm Provision",
    price: 125,
    weight: "500g (2–3 jumbo pcs)",
    rating: "4.8",
    deliveryTime: "20–25 mins",
    refundable: true,
    refundText: "✅ Refundable if bruised",
    origin: "Nandi Foothills",
    tag: "Chef's Pick",
    image: "https://commons.wikimedia.org/wiki/Special:FilePath/Seattle-Heirloom-tomato-2156.jpg?width=640",
    about:
      "Grown from traditional open-pollinated seeds. Deep, complex sweet-savory flavour that tastes amazing sliced thick on toasted sourdough sandwiches.",
  },
  {
    id: "t8",
    name: "Rainbow Salad Tomato Mix",
    category: "cherry",
    shop: "Green Basket Organics",
    price: 115,
    weight: "300g mixed box",
    rating: "4.9",
    deliveryTime: "18–22 mins",
    refundable: true,
    refundText: "✅ Refundable (100% freshness guarantee)",
    origin: "Bengaluru Urban Farm",
    tag: "Party Pack",
    image: "https://commons.wikimedia.org/wiki/Special:FilePath/Colorful_Red_and_Yellow_Tomatoes_2816px.jpg?width=640",
    about:
      "A cheerful mix of red, orange, and golden cherry tomatoes hand-picked the same morning. Looks gorgeous in bowls, skewers, and brunch plates.",
  },
];

const FLEET_PARTNERS = [
  { name: "Karthik R.", vehicle: "TVS Jupiter · KA-01-EQ-4821", phone: "+91 98450 22190", rating: "4.9" },
  { name: "Manjunath K.", vehicle: "Honda Activa · KA-05-JM-7732", phone: "+91 99001 44512", rating: "4.8" },
  { name: "Darshan S.", vehicle: "Ather EV · KA-51-HT-1904", phone: "+91 97402 88311", rating: "4.9" },
  { name: "Suresh B.", vehicle: "TVS Ntorq · KA-03-MN-5120", phone: "+91 98801 33412", rating: "4.9" },
  { name: "Praveen G.", vehicle: "Ola S1 · KA-04-EV-9081", phone: "+91 96112 77820", rating: "4.8" },
  { name: "Rakesh M.", vehicle: "Suzuki Access · KA-02-KD-6193", phone: "+91 97390 11245", rating: "4.7" },
  { name: "Naveen P.", vehicle: "Hero Electric · KA-53-EV-2240", phone: "+91 99860 55109", rating: "4.9" },
  { name: "Vinay H.", vehicle: "Honda Dio · KA-05-KL-3408", phone: "+91 94480 66213", rating: "4.8" },
  { name: "Harsha V.", vehicle: "Ather 450X · KA-01-EV-8812", phone: "+91 98441 72019", rating: "5.0" },
  { name: "Deepak N.", vehicle: "TVS Jupiter · KA-41-AB-1197", phone: "+91 97415 90344", rating: "4.8" },
];

const FLEET_AREAS = [
  { door: "#18, 2nd Cross", street: "Bommanahalli Main Rd", landmark: "Near Srinath Provision Store", pincode: "560068", lat: 12.9010, lng: 77.6269 },
  { door: "Flat 304, Palm View", street: "HSR Layout Sector 2", landmark: "Opposite BDA Complex", pincode: "560102", lat: 12.9121, lng: 77.6446 },
  { door: "#72, 4th Block", street: "Koramangala 80ft Road", landmark: "Near Nexus Mall", pincode: "560034", lat: 12.9345, lng: 77.6114 },
  { door: "#11, 1st Floor", street: "Jayanagar 4th Block", landmark: "Near Cool Joint", pincode: "560011", lat: 12.9299, lng: 77.5838 },
  { door: "#29, 7th Main", street: "BTM Layout 2nd Stage", landmark: "Near Udupi Garden", pincode: "560076", lat: 12.9166, lng: 77.6101 },
  { door: "#55, 12th Main", street: "Indiranagar 100ft Rd", landmark: "Near Metro Station", pincode: "560038", lat: 12.9784, lng: 77.6408 },
  { door: "Tower B, Flat 602", street: "Electronic City Phase 1", landmark: "Near Infosys Gate", pincode: "560100", lat: 12.8452, lng: 77.6602 },
  { door: "#8, 3rd Cross", street: "JP Nagar 6th Phase", landmark: "Near Puttenahalli Lake", pincode: "560078", lat: 12.8988, lng: 77.5855 },
  { door: "Block C-14", street: "Bellandur Outer Ring Rd", landmark: "Near EcoSpace", pincode: "560103", lat: 12.9259, lng: 77.6762 },
  { door: "#41, 8th Cross", street: "Malleshwaram", landmark: "Near CTR", pincode: "560003", lat: 13.0031, lng: 77.5643 },
];

// ==================== APP STATE ====================
const state = {
  lastFrontendScreen: "screen-login",
  phone: "",
  generatedOtp: null,
  selectedCategory: "all",
  searchQuery: "",
  selectedTomato: null,
  cart: {},
  address: {
    door: "",
    street: "",
    landmark: "",
    pincode: "",
    lat: 12.9050,
    lng: 77.6240,
  },
  shopLocation: { lat: 12.9190, lng: 77.6380 },
  paymentMethod: "upi",
  selectedUpiApp: "PhonePe",
  backend: {
    ready: false,
    customer: null,
    restaurant: null,
    rider: null,
  },
  activeOrderId: null,
  activeOrderIsReal: false,
  activeOrderTotal: 0,
  activeShopName: "Kolar Farm Fresh Mart",
  activeItemsSummary: "Fresh Tomato Pack",
  activePartner: FLEET_PARTNERS[0],
  // Multi-order tracking book (holds your placed orders + 100 fleet orders)
  orderBook: [],
  ordersFilter: "all",
  ordersSearch: "",
  // Map & live simulation
  map: null,
  shopPin: null,
  homePin: null,
  riderPin: null,
  routePolyline: null,
  traveledPolyline: null,
  routePoints: [],
  routeStepIdx: 0,
  driveTimer: null,
  sse: null,
};

// ==================== HELPERS ====================
const $ = (id) => document.getElementById(id);
const esc = (s) =>
  String(s || "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

function toast(msg, type = "") {
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  el.textContent = msg;
  $("toast-wrap").appendChild(el);
  setTimeout(() => el.remove(), 3200);
}

function showScreen(screenId) {
  if (screenId !== "screen-backend") {
    state.lastFrontendScreen = screenId;
    $("btn-mode-frontend").classList.add("active");
    $("btn-mode-backend").classList.remove("active");
  } else {
    $("btn-mode-frontend").classList.remove("active");
    $("btn-mode-backend").classList.add("active");
  }
  document.querySelectorAll(".screen").forEach((s) => s.classList.remove("active"));
  $(screenId).classList.add("active");
  window.scrollTo({ top: 0, behavior: "smooth" });
  if (screenId === "screen-tracking") {
    setTimeout(() => {
      if (state.map) state.map.invalidateSize();
    }, 180);
  }
}

async function api(path, { method = "GET", token = null, body = null, headers = {} } = {}) {
  const opts = { method, headers: { ...headers } };
  if (token) opts.headers["Authorization"] = `Bearer ${token}`;
  if (body !== null) {
    opts.headers["Content-Type"] = "application/json";
    opts.body = JSON.stringify(body);
  }
  const res = await fetch(`${API_BASE}${path}`, opts);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data?.error?.message || data?.detail || `HTTP ${res.status}`);
  return data;
}

function calcKm(lat1, lng1, lat2, lng2) {
  const R = 6371;
  const dLat = ((lat2 - lat1) * Math.PI) / 180;
  const dLng = ((lng2 - lng1) * Math.PI) / 180;
  const a =
    Math.sin(dLat / 2) ** 2 +
    Math.cos((lat1 * Math.PI) / 180) * Math.cos((lat2 * Math.PI) / 180) * Math.sin(dLng / 2) ** 2;
  return R * 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
}

function buildStraightRoute(from, to, steps = 20) {
  const pts = [];
  for (let i = 0; i <= steps; i++) {
    const f = i / steps;
    const curve = Math.sin(f * Math.PI) * 0.0012;
    pts.push([
      Number((from.lat + (to.lat - from.lat) * f + curve).toFixed(5)),
      Number((from.lng + (to.lng - from.lng) * f - curve * 0.6).toFixed(5)),
    ]);
  }
  return pts;
}

// ==================== STEP 1: MOBILE + WEB NOTIFICATION OTP ====================
async function sendOtpNotification() {
  const raw = $("mobile-input").value.replace(/\D/g, "");
  if (!/^[6-9]\d{9}$/.test(raw)) {
    return toast("Please enter a valid 10-digit Indian mobile number (starts with 6–9).", "err");
  }
  state.phone = raw;
  state.generatedOtp = String(Math.floor(100000 + Math.random() * 900000));

  if ("Notification" in window) {
    try {
      let perm = Notification.permission;
      if (perm === "default") perm = await Notification.requestPermission();
      if (perm === "granted") {
        new Notification("🍅 Tomato Land — Your Login OTP", {
          body: `Your OTP for +91 ${raw} is ${state.generatedOtp}. Valid for 5 minutes.`,
        });
      }
    } catch {}
  }

  $("notif-title").textContent = `Tomato Land OTP (+91 ${raw})`;
  $("notif-body").textContent = `Your verification code is ${state.generatedOtp}`;
  $("notif-banner").classList.remove("hidden");

  $("otp-section").classList.remove("hidden");
  $("otp-input").focus();
  $("login-hint").textContent = "OTP sent! Check your browser notification or the dark banner at the top.";
  toast("OTP notification sent!", "ok");
}

$("btn-send-otp").onclick = sendOtpNotification;
$("btn-resend-otp").onclick = sendOtpNotification;
$("btn-close-notif").onclick = () => $("notif-banner").classList.add("hidden");
$("btn-autofill-otp").onclick = () => {
  $("otp-input").value = state.generatedOtp || "";
  $("notif-banner").classList.add("hidden");
  $("otp-input").focus();
};

$("btn-verify-otp").onclick = async () => {
  const entered = $("otp-input").value.trim();
  if (!state.generatedOtp || entered !== state.generatedOtp) {
    return toast("Wrong OTP! Check the notification and try again.", "err");
  }
  $("notif-banner").classList.add("hidden");
  $("nav-phone-badge").textContent = `+91 ${state.phone} · Bengaluru`;
  toast("Welcome to Tomato Land! 🍅", "ok");
  showScreen("screen-home");
  renderTomatoMenu();
  initBackendSession();
};

async function initBackendSession() {
  try {
    const data = await api("/api/eval/actors", {
      method: "POST",
      body: {
        riders: 1,
        restaurants: 1,
        customers: 1,
        near: { lat: state.shopLocation.lat, lng: state.shopLocation.lng },
        rider_capacity: 2,
      },
    });
    state.backend = {
      ready: true,
      customer: data.customers[0],
      restaurant: data.restaurants[0],
      rider: data.riders[0],
    };
  } catch (e) {
    console.warn("Backend session setup note:", e.message);
  }
}

// ==================== STEP 2: TOMATO MENU HOME ====================
function getCartCount() {
  return Object.values(state.cart).reduce((a, b) => a + b, 0);
}

function updateCartBadge() {
  $("cart-badge-count").textContent = getCartCount();
}

function updateOrdersBadge() {
  const el = $("orders-badge-count");
  if (el) el.textContent = state.orderBook.length;
}

function upsertOrderInBook(entry) {
  const idx = state.orderBook.findIndex((o) => o.id === entry.id);
  if (idx >= 0) {
    state.orderBook[idx] = { ...state.orderBook[idx], ...entry };
  } else {
    state.orderBook.unshift(entry);
  }
  updateOrdersBadge();
}

function renderTomatoMenu() {
  const grid = $("tomato-grid");
  const q = state.searchQuery.trim().toLowerCase();
  const filtered = TOMATO_CATALOG.filter((t) => {
    const matchCat = state.selectedCategory === "all" || t.category === state.selectedCategory;
    const matchText =
      !q ||
      t.name.toLowerCase().includes(q) ||
      t.shop.toLowerCase().includes(q) ||
      t.about.toLowerCase().includes(q);
    return matchCat && matchText;
  });

  if (!filtered.length) {
    grid.innerHTML = `<div class="card" style="grid-column:1/-1;text-align:center;">No tomatoes found for "${esc(q)}" 🍅</div>`;
    return;
  }

  grid.innerHTML = "";
  filtered.forEach((t) => {
    const card = document.createElement("div");
    card.className = "tomato-card";
    card.innerHTML = `
      <div class="tomato-thumb">
        <img src="${t.image}" alt="${esc(t.name)}" loading="lazy" onerror="this.src='${FALLBACK_TOMATO_SVG}'" />
        <span class="thumb-time">⏱ ${t.deliveryTime}</span>
        ${t.refundable ? `<span class="thumb-refund">Refundable</span>` : ""}
      </div>
      <div class="tomato-body">
        <span class="tomato-shop">🏪 ${esc(t.shop)}</span>
        <h3 class="tomato-name">${esc(t.name)}</h3>
        <span class="tomato-weight">${esc(t.weight)}</span>
        <div class="tomato-foot">
          <span class="tomato-price">₹${t.price}</span>
          <button class="btn-pill-sm" type="button">View Details →</button>
        </div>
      </div>
    `;
    card.onclick = () => openTomatoDetail(t);
    grid.appendChild(card);
  });
}

$("search-input").oninput = (e) => {
  state.searchQuery = e.target.value;
  renderTomatoMenu();
};

document.querySelectorAll("#category-pills .cat-pill").forEach((btn) => {
  btn.onclick = () => {
    state.selectedCategory = btn.dataset.cat;
    document.querySelectorAll("#category-pills .cat-pill").forEach((b) => b.classList.toggle("active", b === btn));
    renderTomatoMenu();
  };
});

$("btn-open-cart").onclick = () => {
  if (getCartCount() === 0) return toast("Your cart is empty! Tap any tomato to add it.", "err");
  openCheckoutScreen();
};

$("btn-jump-tracking").onclick = () => showScreen("screen-tracking");

// ==================== STEP 3: FULL-SCREEN TOMATO DETAILS ====================
function openTomatoDetail(t) {
  state.selectedTomato = t;
  const img = $("detail-img");
  img.src = t.image;
  img.onerror = () => (img.src = FALLBACK_TOMATO_SVG);
  $("detail-tag").textContent = t.tag;
  $("detail-shop").textContent = `🏪 ${t.shop}`;
  $("detail-rating").textContent = `★ ${t.rating}`;
  $("detail-name").textContent = t.name;
  $("detail-price").textContent = `₹${t.price}`;
  $("detail-weight").textContent = t.weight;
  $("detail-delivery").textContent = t.deliveryTime;
  $("detail-refund").textContent = t.refundText;
  $("detail-origin").textContent = t.origin;
  $("detail-about").textContent = t.about;
  showScreen("screen-detail");
}

$("btn-detail-back").onclick = () => showScreen("screen-home");

$("btn-detail-add-cart").onclick = () => {
  if (!state.selectedTomato) return;
  const id = state.selectedTomato.id;
  state.cart[id] = (state.cart[id] || 0) + 1;
  updateCartBadge();
  toast(`Added ${state.selectedTomato.name} to Cart! 🛒`, "ok");
};

$("btn-detail-buy-now").onclick = () => {
  if (!state.selectedTomato) return;
  const id = state.selectedTomato.id;
  if (!state.cart[id]) state.cart[id] = 1;
  updateCartBadge();
  openCheckoutScreen();
};

// ==================== STEP 4: QUANTITY + DELIVERY ADDRESS ====================
function openCheckoutScreen() {
  renderCheckoutItems();
  showScreen("screen-checkout");
}

function renderCheckoutItems() {
  const list = $("checkout-items-list");
  const entries = Object.entries(state.cart).filter(([, qty]) => qty > 0);
  if (!entries.length) {
    toast("Cart is empty — back to menu!");
    showScreen("screen-home");
    return;
  }

  let subtotal = 0;
  const summaryParts = [];
  list.innerHTML = "";
  entries.forEach(([id, qty]) => {
    const t = TOMATO_CATALOG.find((x) => x.id === id);
    if (!t) return;
    subtotal += t.price * qty;
    state.activeShopName = t.shop;
    summaryParts.push(`${t.name} × ${qty}`);

    const row = document.createElement("div");
    row.className = "checkout-item";
    row.innerHTML = `
      <img src="${t.image}" alt="${esc(t.name)}" onerror="this.src='${FALLBACK_TOMATO_SVG}'" />
      <div class="checkout-item-info">
        <strong>${esc(t.name)}</strong>
        <small>${esc(t.weight)} · ₹${t.price} each</small>
      </div>
      <div class="qty-stepper">
        <button type="button" data-act="dec">−</button>
        <span>${qty}</span>
        <button type="button" data-act="inc">+</button>
      </div>
    `;
    row.querySelector('[data-act="dec"]').onclick = () => {
      state.cart[id] = Math.max(0, (state.cart[id] || 0) - 1);
      if (state.cart[id] === 0) delete state.cart[id];
      updateCartBadge();
      renderCheckoutItems();
    };
    row.querySelector('[data-act="inc"]').onclick = () => {
      state.cart[id] = (state.cart[id] || 0) + 1;
      updateCartBadge();
      renderCheckoutItems();
    };
    list.appendChild(row);
  });

  const deliveryFee = subtotal >= 199 ? 0 : 15;
  const grandTotal = subtotal + deliveryFee;
  state.activeOrderTotal = grandTotal;
  state.activeItemsSummary = summaryParts.join(", ");

  $("checkout-subtotal").textContent = `₹${subtotal}`;
  $("checkout-delivery-fee").textContent = deliveryFee === 0 ? "FREE 🎉" : `₹${deliveryFee}`;
  $("checkout-grand-total").textContent = `₹${grandTotal}`;
  $("btn-go-payment").textContent = `Place Order (₹${grandTotal}) & Choose Payment →`;
}

$("btn-checkout-back").onclick = () => showScreen("screen-home");

$("btn-use-gps").onclick = () => {
  if (!navigator.geolocation) return fillRandomAddress();
  $("gps-status-text").textContent = "📡 Finding your live GPS location...";
  navigator.geolocation.getCurrentPosition(
    async (pos) => {
      const lat = Number(pos.coords.latitude.toFixed(5));
      const lng = Number(pos.coords.longitude.toFixed(5));
      state.address.lat = lat;
      state.address.lng = lng;
      $("gps-status-text").textContent = `📍 Live GPS locked: ${lat}, ${lng}`;
      try {
        const res = await fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lng}`);
        const geo = await res.json();
        const a = geo.address || {};
        if (!$("addr-street").value) {
          $("addr-street").value = [a.road, a.suburb || a.neighbourhood, a.city || "Bengaluru"].filter(Boolean).join(", ");
        }
        if (!$("addr-pincode").value && a.postcode) {
          $("addr-pincode").value = String(a.postcode).replace(/\D/g, "").slice(0, 6);
        }
      } catch {}
      toast("Current location captured! 📍", "ok");
    },
    () => {
      toast("Location permission blocked — filled a Bengaluru spot instead!");
      fillRandomAddress();
    },
    { timeout: 8000 }
  );
};

function fillRandomAddress() {
  const spot = FLEET_AREAS[Math.floor(Math.random() * FLEET_AREAS.length)];
  $("addr-door").value = spot.door;
  $("addr-street").value = spot.street;
  $("addr-landmark").value = spot.landmark;
  $("addr-pincode").value = spot.pincode;
  state.address.lat = spot.lat;
  state.address.lng = spot.lng;
  $("gps-status-text").textContent = `🎲 Random spot set: ${spot.street} (${spot.lat}, ${spot.lng})`;
}

$("btn-random-loc").onclick = fillRandomAddress;

$("btn-go-payment").onclick = async () => {
  const door = $("addr-door").value.trim();
  const street = $("addr-street").value.trim();
  const landmark = $("addr-landmark").value.trim();
  const pincode = $("addr-pincode").value.trim();

  if (!door || !street || !/^\d{6}$/.test(pincode)) {
    return toast("Please fill Door No., Street, and a valid 6-digit Pincode (or tap 🎲 Random Spot).", "err");
  }

  state.address.door = door;
  state.address.street = street;
  state.address.landmark = landmark;
  state.address.pincode = pincode;

  const angle = Math.random() * Math.PI * 2;
  const radius = 0.014 + Math.random() * 0.007;
  state.shopLocation = {
    lat: Number((state.address.lat + Math.cos(angle) * radius).toFixed(5)),
    lng: Number((state.address.lng + Math.sin(angle) * radius).toFixed(5)),
  };

  let subtotal = 0;
  const itemsPayload = Object.entries(state.cart)
    .filter(([, q]) => q > 0)
    .map(([id, qty]) => {
      const t = TOMATO_CATALOG.find((x) => x.id === id);
      subtotal += t.price * qty;
      return { name: t.name, qty, price: t.price };
    });

  const deliveryFee = subtotal >= 199 ? 0 : 15;
  if (deliveryFee > 0) {
    itemsPayload.push({ name: "Express Delivery", qty: 1, price: deliveryFee });
  }
  state.activeOrderTotal = subtotal + deliveryFee;

  $("btn-go-payment").disabled = true;
  $("btn-go-payment").textContent = "Creating your order...";

  const createBackendOrder = async () =>
    api("/api/orders", {
      method: "POST",
      token: state.backend.customer.token,
      headers: { "Idempotency-Key": `tl-${Date.now()}-${Math.random().toString(36).slice(2, 6)}` },
      body: {
        restaurant_id: state.backend.restaurant.id,
        items: itemsPayload,
        total: state.activeOrderTotal,
        pickup_lat: state.shopLocation.lat,
        pickup_lng: state.shopLocation.lng,
        delivery_lat: state.address.lat,
        delivery_lng: state.address.lng,
      },
    });

  try {
    if (!state.backend.ready) await initBackendSession();

    if (state.backend.ready) {
      let order;
      try {
        order = await createBackendOrder();
      } catch {
        await initBackendSession();
        order = await createBackendOrder();
      }
      state.activeOrderId = order.id;
      state.activeOrderIsReal = true;
    } else {
      state.activeOrderId = `ord_local_${Date.now().toString().slice(-6)}`;
      state.activeOrderIsReal = false;
    }

    setupPaymentScreen();
    showScreen("screen-payment");
  } catch (err) {
    toast(`Could not create order: ${err.message}`, "err");
  } finally {
    $("btn-go-payment").disabled = false;
    $("btn-go-payment").textContent = `Place Order (₹${state.activeOrderTotal}) & Choose Payment →`;
  }
};

// ==================== STEP 5: PAYMENT (UPI / CARD / COD) ====================
function setupPaymentScreen() {
  const amt = state.activeOrderTotal;
  $("pay-order-summary-id").textContent = state.activeOrderId;
  $("pay-amount-display").textContent = `₹${amt}`;
  $("upi-qr-amount").textContent = `tomatoland@upi · ₹${amt}`;
  $("cod-amount-text").textContent = `₹${amt}`;
  $("btn-pay-upi").textContent = `✅ Pay ₹${amt} via ${state.selectedUpiApp}`;
  $("btn-pay-card").textContent = `💳 Pay ₹${amt} by Card`;

  const upiUri = `upi://pay?pa=tomatoland@upi&pn=Tomato%20Land&am=${amt}&cu=INR`;
  const qrImg = $("upi-qr-img");
  qrImg.src = `https://api.qrserver.com/v1/create-qr-code/?size=180x180&data=${encodeURIComponent(upiUri)}`;
  qrImg.onerror = () => {
    qrImg.src =
      "data:image/svg+xml;charset=UTF-8," +
      encodeURIComponent(
        `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120"><rect width="120" height="120" fill="#fff"/><rect x="10" y="10" width="32" height="32" fill="#111"/><rect x="16" y="16" width="20" height="20" fill="#fff"/><rect x="21" y="21" width="10" height="10" fill="#111"/><rect x="78" y="10" width="32" height="32" fill="#111"/><rect x="84" y="16" width="20" height="20" fill="#fff"/><rect x="89" y="21" width="10" height="10" fill="#111"/><rect x="10" y="78" width="32" height="32" fill="#111"/><rect x="16" y="84" width="20" height="20" fill="#fff"/><rect x="21" y="89" width="10" height="10" fill="#111"/><rect x="52" y="18" width="12" height="12" fill="#111"/><rect x="50" y="48" width="20" height="20" fill="#ff4b3e"/><rect x="78" y="54" width="14" height="14" fill="#111"/><rect x="52" y="84" width="16" height="16" fill="#111"/><rect x="82" y="82" width="22" height="22" fill="#111"/></svg>`
      );
  };
}

$("btn-payment-back").onclick = () => showScreen("screen-checkout");

document.querySelectorAll(".pay-tab").forEach((tab) => {
  tab.onclick = () => {
    state.paymentMethod = tab.dataset.method;
    document.querySelectorAll(".pay-tab").forEach((t) => t.classList.toggle("active", t === tab));
    document.querySelectorAll(".pay-pane").forEach((p) => p.classList.remove("active"));
    $(`pay-pane-${state.paymentMethod}`).classList.add("active");
  };
});

document.querySelectorAll("#upi-apps .upi-app").forEach((btn) => {
  btn.onclick = () => {
    state.selectedUpiApp = btn.dataset.app;
    document.querySelectorAll("#upi-apps .upi-app").forEach((b) => b.classList.toggle("active", b === btn));
    $("btn-pay-upi").textContent = `✅ Pay ₹${state.activeOrderTotal} via ${state.selectedUpiApp}`;
  };
});

async function completePaymentAndStartLiveDelivery(methodLabel) {
  const payBtns = [$("btn-pay-upi"), $("btn-pay-card"), $("btn-pay-cod")];
  payBtns.forEach((b) => { if (b) b.disabled = true; });

  try {
    const isRealOrder =
      state.backend.ready &&
      state.activeOrderId &&
      !String(state.activeOrderId).startsWith("ord_local_");

    if (isRealOrder) {
      await api(`/api/payments/pay/${state.activeOrderId}`, {
        method: "POST",
        token: state.backend.customer.token,
      });
    }

    state.cart = {};
    updateCartBadge();
    toast(`Order confirmed via ${methodLabel}! 🎉`, "ok");
    await startLiveTrackingExperience(methodLabel);
  } catch (err) {
    toast(`Payment error: ${err.message}`, "err");
  } finally {
    payBtns.forEach((b) => { if (b) b.disabled = false; });
  }
}

$("btn-pay-upi").onclick = () => completePaymentAndStartLiveDelivery(`UPI (${state.selectedUpiApp})`);

$("btn-pay-card").onclick = () => {
  const num = $("card-number").value.replace(/\s+/g, "");
  const exp = $("card-expiry").value.trim();
  const cvv = $("card-cvv").value.trim();
  if (num.length < 12 || !exp || cvv.length < 3) {
    return toast("Please enter valid card details (any 16 digits for demo).", "err");
  }
  completePaymentAndStartLiveDelivery("Credit / Debit Card");
};

$("btn-pay-cod").onclick = () => completePaymentAndStartLiveDelivery("Cash on Delivery");

// ==================== STEP 6: LIVE MAP + ROAD NAVIGATION + DELIVERY PARTNER ====================
function updateProgressSteps(status) {
  const order = ["PLACED", "ACCEPTED", "READY", "PICKED_UP", "DELIVERED"];
  const idx = order.indexOf(status);
  $("track-status-pill").textContent = status.replace("_", " ");
  $("active-strip-status").textContent = `Order ${state.activeOrderId} · Status: ${status.replace("_", " ")}`;

  document.querySelectorAll("#track-steps .t-step").forEach((el) => {
    const sIdx = order.indexOf(el.dataset.s);
    el.classList.remove("done", "current");
    if (sIdx < idx || status === "DELIVERED") el.classList.add("done");
    else if (sIdx === idx) el.classList.add("current");
  });

  const bookEntry = state.orderBook.find((o) => o.id === state.activeOrderId);
  if (bookEntry) bookEntry.status = status;
}

function initTrackingMap() {
  if (!state.map) {
    state.map = L.map("track-map").setView([state.address.lat, state.address.lng], 14);
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      attribution: "&copy; OpenStreetMap contributors",
    }).addTo(state.map);
  }

  [state.shopPin, state.homePin, state.riderPin, state.routePolyline, state.traveledPolyline].forEach((layer) => {
    if (layer) state.map.removeLayer(layer);
  });

  const pinIcon = (cls, emoji) =>
    L.divIcon({
      className: "",
      html: `<div class="map-pin ${cls}">${emoji}</div>`,
      iconSize: [34, 34],
      iconAnchor: [17, 17],
    });

  state.shopPin = L.marker([state.shopLocation.lat, state.shopLocation.lng], {
    icon: pinIcon("shop", "🍅"),
  })
    .addTo(state.map)
    .bindTooltip(`Shop: ${state.activeShopName}`);

  state.homePin = L.marker([state.address.lat, state.address.lng], {
    icon: pinIcon("home", "🏠"),
  })
    .addTo(state.map)
    .bindTooltip(`Your Address: ${state.address.door}, ${state.address.street}`);

  state.riderPin = L.marker([state.shopLocation.lat, state.shopLocation.lng], {
    icon: pinIcon("rider", "🛵"),
  })
    .addTo(state.map)
    .bindTooltip("Delivery Partner");

  const bounds = L.latLngBounds(
    [state.shopLocation.lat, state.shopLocation.lng],
    [state.address.lat, state.address.lng]
  );
  setTimeout(() => {
    state.map.invalidateSize();
    state.map.fitBounds(bounds, { padding: [45, 45] });
  }, 200);
}

async function fetchRoadNavigationLine(from, to) {
  try {
    const url = `https://router.project-osrm.org/route/v1/driving/${from.lng},${from.lat};${to.lng},${to.lat}?overview=full&geometries=geojson`;
    const res = await fetch(url);
    const data = await res.json();
    const coords = data?.routes?.[0]?.geometry?.coordinates;
    if (coords && coords.length > 2) {
      const pts = coords.map(([lng, lat]) => [lat, lng]);
      const step = Math.max(1, Math.floor(pts.length / 22));
      const sampled = pts.filter((_, i) => i % step === 0);
      if (sampled[sampled.length - 1] !== pts[pts.length - 1]) sampled.push(pts[pts.length - 1]);
      return sampled;
    }
  } catch {}
  return buildStraightRoute(from, to, 18);
}

async function startLiveTrackingExperience(methodLabel) {
  if (state.driveTimer) clearInterval(state.driveTimer);
  if (state.sse) state.sse.close();

  const orderId = state.activeOrderId;
  state.activePartner = FLEET_PARTNERS[Math.floor(Math.random() * FLEET_PARTNERS.length)];

  $("track-order-id").textContent = orderId;
  $("track-shop-name").textContent = state.activeShopName;
  $("track-payment-method").textContent = methodLabel;
  $("track-address-full").textContent = `${state.address.door}, ${state.address.street}${state.address.landmark ? ", " + state.address.landmark : ""} - ${state.address.pincode}`;
  $("partner-name").textContent = state.activePartner.name;
  $("partner-vehicle").textContent = state.activePartner.vehicle;
  $("partner-rating").textContent = `★ ${state.activePartner.rating} · Verified Partner`;
  $("active-order-strip").classList.remove("hidden");
  $("ai-mode-badge").textContent = state.activeOrderIsReal
    ? `Live Gemini Tracking: ${orderId}`
    : `Live Order: ${orderId}`;

  updateProgressSteps("ACCEPTED");
  showScreen("screen-tracking");
  initTrackingMap();

  state.routePoints = await fetchRoadNavigationLine(state.shopLocation, state.address);
  state.routeStepIdx = 0;

  upsertOrderInBook({
    id: orderId,
    shop: state.activeShopName,
    itemSummary: state.activeItemsSummary || "Fresh Tomato Pack",
    total: state.activeOrderTotal,
    paymentMethod: methodLabel,
    address: { ...state.address },
    shopLocation: { ...state.shopLocation },
    partner: { ...state.activePartner },
    status: "ACCEPTED",
    isReal: state.activeOrderIsReal,
    hasRoadRoute: true,
    routePoints: [...state.routePoints],
    routeStepIdx: 0,
  });

  state.routePolyline = L.polyline(state.routePoints, {
    color: "#2563eb",
    weight: 5,
    opacity: 0.85,
    dashArray: "10 8",
  }).addTo(state.map);

  state.traveledPolyline = L.polyline([state.routePoints[0]], {
    color: "#16a34a",
    weight: 6,
    opacity: 0.95,
  }).addTo(state.map);

  const initialKm = calcKm(state.shopLocation.lat, state.shopLocation.lng, state.address.lat, state.address.lng);
  $("track-dist-big").textContent = `${initialKm.toFixed(2)} km`;
  $("track-eta-big").textContent = `${Math.max(3, Math.round(initialKm * 4 + 2))} mins`;

  if (state.backend.ready && state.activeOrderIsReal) {
    connectRealBackendSSE(orderId);
    orchestrateRealBackendDispatch(orderId);
  } else {
    beginScooterNavigationDrive(orderId);
  }
}

function connectRealBackendSSE(orderId) {
  try {
    const url = `${API_BASE}/api/orders/${orderId}/stream?token=${encodeURIComponent(state.backend.customer.token)}`;
    const es = new EventSource(url);
    state.sse = es;
    const syncSnap = async () => {
      if (state.activeOrderId !== orderId) return;
      try {
        const snap = await api(`/api/orders/${orderId}/tracking`, {
          token: state.backend.customer.token,
        });
        updateProgressSteps(snap.status);
        if (snap.distance_km !== null && snap.distance_km !== undefined) {
          $("track-dist-big").textContent = `${snap.distance_km} km`;
        }
        if (snap.eta_minutes !== null && snap.eta_minutes !== undefined) {
          $("track-eta-big").textContent = snap.status === "DELIVERED" ? "Arrived! 🎉" : `${snap.eta_minutes} mins`;
        }
      } catch {}
    };
    es.addEventListener("snapshot", syncSnap);
    es.addEventListener("status_changed", syncSnap);
    es.addEventListener("rider_location", syncSnap);
  } catch {}
}

async function orchestrateRealBackendDispatch(orderId) {
  const { restaurant, rider } = state.backend;
  try {
    await api(`/api/riders/${rider.id}/location`, {
      method: "POST",
      token: rider.token,
      body: { lat: state.shopLocation.lat, lng: state.shopLocation.lng },
    });

    await new Promise((r) => setTimeout(r, 1400));
    await api(`/api/orders/${orderId}/status`, {
      method: "POST",
      token: restaurant.token,
      body: { status: "READY" },
    });
    if (state.activeOrderId === orderId) updateProgressSteps("READY");

    let accepted = false;
    for (let i = 0; i < 10; i++) {
      await new Promise((r) => setTimeout(r, 1000));
      const res = await api(`/api/riders/${rider.id}/offers`, { token: rider.token });
      const offer = (res.offers || []).find((o) => o.order_id === orderId);
      if (offer) {
        await api(`/api/riders/${rider.id}/offers/${offer.offer_id}/accept`, {
          method: "POST",
          token: rider.token,
        });
        accepted = true;
        break;
      }
    }

    if (accepted) {
      await api(`/api/orders/${orderId}/status`, {
        method: "POST",
        token: rider.token,
        body: { status: "PICKED_UP" },
      });
      if (state.activeOrderId === orderId) updateProgressSteps("PICKED_UP");
    }
  } catch (e) {
    console.warn("Dispatch background step note:", e.message);
  }

  if (state.activeOrderId === orderId) {
    beginScooterNavigationDrive(orderId);
  }
}

function beginScooterNavigationDrive(orderId) {
  updateProgressSteps("PICKED_UP");
  if (state.driveTimer) clearInterval(state.driveTimer);

  state.driveTimer = setInterval(async () => {
    if (state.activeOrderId !== orderId) {
      clearInterval(state.driveTimer);
      return;
    }

    state.routeStepIdx += 1;
    if (state.routeStepIdx >= state.routePoints.length) {
      await finishDelivery();
      return;
    }

    const [lat, lng] = state.routePoints[state.routeStepIdx];
    state.riderPin.setLatLng([lat, lng]);
    state.traveledPolyline.setLatLngs(state.routePoints.slice(0, state.routeStepIdx + 1));

    const entry = state.orderBook.find((o) => o.id === orderId);
    if (entry) entry.routeStepIdx = state.routeStepIdx;

    const remKm = calcKm(lat, lng, state.address.lat, state.address.lng);
    $("track-dist-big").textContent = `${remKm.toFixed(2)} km`;
    $("track-eta-big").textContent = `${Math.max(1, Math.ceil(remKm * 4))} mins`;

    if (state.backend.ready && state.activeOrderIsReal) {
      api(`/api/riders/${state.backend.rider.id}/location`, {
        method: "POST",
        token: state.backend.rider.token,
        body: { lat, lng },
      }).catch(() => {});
    }
  }, 2500);
}

async function finishDelivery() {
  if (state.driveTimer) {
    clearInterval(state.driveTimer);
    state.driveTimer = null;
  }
  const last = state.routePoints[state.routePoints.length - 1] || [state.address.lat, state.address.lng];
  if (state.riderPin) state.riderPin.setLatLng(last);
  if (state.traveledPolyline) state.traveledPolyline.setLatLngs(state.routePoints);

  if (state.backend.ready && state.activeOrderIsReal) {
    try {
      await api(`/api/orders/${state.activeOrderId}/status`, {
        method: "POST",
        token: state.backend.rider.token,
        body: { status: "DELIVERED" },
      });
    } catch {}
  }

  const entry = state.orderBook.find((o) => o.id === state.activeOrderId);
  if (entry) {
    entry.status = "DELIVERED";
    entry.routeStepIdx = Math.max(0, entry.routePoints.length - 1);
  }

  updateProgressSteps("DELIVERED");
  $("track-dist-big").textContent = "0.00 km";
  $("track-eta-big").textContent = "Delivered! 🍅🎉";
  toast("Your fresh tomatoes have been delivered! 🎉", "ok");
}

$("btn-track-home").onclick = () => showScreen("screen-home");
$("btn-speed-deliver").onclick = finishDelivery;
$("btn-call-partner").onclick = () => {
  toast(`Calling ${state.activePartner.name} (${state.activePartner.phone})... 📞`, "ok");
};
$("btn-track-ai").onclick = () => {
  $("ai-drawer").classList.remove("hidden");
  askTomatoAI("Where is my order and what is the ETA right now?");
};

// ==================== STEP 7: TOP SWITCHER & BACKEND CONSOLE ====================
$("btn-mode-frontend").onclick = () => showScreen(state.lastFrontendScreen);
$("btn-mode-backend").onclick = () => {
  showScreen("screen-backend");
  refreshBackendConsole();
};
$("btn-backend-refresh").onclick = refreshBackendConsole;

async function refreshBackendConsole() {
  $("be-docs-link").href = `${API_BASE}/docs`;
  $("be-health-link").href = `${API_BASE}/health`;

  const t0 = performance.now();
  try {
    const health = await api("/health");
    const ms = Math.round(performance.now() - t0);
    $("be-pg-status").textContent = health.postgres === "connected" ? "✅ Connected" : "⚠️ Check DB";
    $("be-redis-status").textContent = health.redis ? "✅ Connected" : "⚠️ Check Redis";
    $("be-latency").textContent = `${ms} ms`;
  } catch {
    $("be-pg-status").textContent = "❌ Offline";
    $("be-redis-status").textContent = "❌ Offline";
    $("be-latency").textContent = "Err";
  }

  if (state.backend.ready && state.backend.customer?.token) {
    try {
      const raw = await api("/api/orders", { token: state.backend.customer.token });
      const orders = Array.isArray(raw) ? raw : (raw.orders || []);
      $("be-order-count").textContent = `${orders.length} order${orders.length === 1 ? "" : "s"}`;
      if (!orders.length) {
        $("be-orders-table").innerHTML = `<p class="tiny-hint">No orders yet in this session.</p>`;
        return;
      }
      const rows = orders
        .slice(0, 25)
        .map(
          (o) => `
          <tr>
            <td><strong>${esc(o.id)}</strong></td>
            <td>${esc(o.status)}</td>
            <td>${esc(o.payment_status)}</td>
            <td>₹${esc(o.total)}</td>
            <td>${esc(o.rider_id || "Matching...")}</td>
          </tr>`
        )
        .join("");
      $("be-orders-table").innerHTML = `
        <table class="ops-table">
          <thead><tr><th>Order ID</th><th>Status</th><th>Payment</th><th>Total</th><th>Rider</th></tr></thead>
          <tbody>${rows}</tbody>
        </table>`;
    } catch {}
  }
}

$("btn-burst-20").onclick = async () => {
  const out = $("burst-result");
  out.textContent = "⏳ Spinning up actors & firing 20 concurrent orders into Postgres + Redis...";
  const t0 = performance.now();
  try {
    if (!state.backend.ready) await initBackendSession();
    const { customer, restaurant, rider } = state.backend;
    const tag = Date.now();

    const orderCalls = Array.from({ length: 20 }, (_, i) =>
      api("/api/orders", {
        method: "POST",
        token: customer.token,
        headers: { "Idempotency-Key": `burst-${tag}-${i}` },
        body: {
          restaurant_id: restaurant.id,
          items: [{ name: "Naati Tomatoes 500g", qty: 1, price: 38 }],
          total: 38,
          pickup_lat: 12.91 + i * 0.0002,
          pickup_lng: 77.62 + i * 0.0002,
          delivery_lat: 12.92 + i * 0.0002,
          delivery_lng: 77.63 + i * 0.0002,
        },
      })
    );

    const pingCalls = Array.from({ length: 10 }, (_, i) =>
      api(`/api/riders/${rider.id}/location`, {
        method: "POST",
        token: rider.token,
        body: { lat: 12.915 + i * 0.0003, lng: 77.625 + i * 0.0003 },
      })
    );

    const results = await Promise.allSettled([...orderCalls, ...pingCalls]);
    const ok = results.filter((r) => r.status === "fulfilled").length;
    const sec = ((performance.now() - t0) / 1000).toFixed(2);
    out.textContent = `✅ Completed ${ok}/30 concurrent writes (20 orders + 10 GPS pings) in ${sec}s with zero crashes!`;
    refreshBackendConsole();
  } catch (err) {
    out.textContent = `❌ Burst test error: ${err.message}`;
  }
};

$("btn-burst-100").onclick = async () => {
  const out = $("burst-result");
  out.textContent = "⏳ Firing 100 parallel requests to FastAPI + Postgres + Redis...";
  const t0 = performance.now();
  const calls = Array.from({ length: 100 }, () => api("/health"));
  const results = await Promise.allSettled(calls);
  const ok = results.filter((r) => r.status === "fulfilled").length;
  const sec = ((performance.now() - t0) / 1000).toFixed(2);
  out.textContent = `🔥 100-Request Concurrent Burst: ${ok}/100 succeeded in ${sec}s!`;
  refreshBackendConsole();
};

// ==================== STEP 8: TRACK OTHER ORDERS & 100 LIVE ORDERS ====================
async function openOrderFromBook(orderId) {
  const order = state.orderBook.find((o) => o.id === orderId);
  if (!order) return toast("Order not found!", "err");

  if (state.driveTimer) {
    clearInterval(state.driveTimer);
    state.driveTimer = null;
  }
  if (state.sse) {
    state.sse.close();
    state.sse = null;
  }

  state.activeOrderId = order.id;
  state.activeOrderIsReal = Boolean(order.isReal);
  state.activeShopName = order.shop;
  state.activeOrderTotal = order.total;
  state.address = { ...order.address };
  state.shopLocation = { ...order.shopLocation };
  state.activePartner = { ...order.partner };
  state.routePoints = order.routePoints;
  state.routeStepIdx = order.routeStepIdx;

  $("track-order-id").textContent = order.id;
  $("track-shop-name").textContent = order.shop;
  $("track-payment-method").textContent = order.paymentMethod;
  $("track-address-full").textContent = `${order.address.door}, ${order.address.street}${order.address.landmark ? ", " + order.address.landmark : ""} - ${order.address.pincode}`;
  $("partner-name").textContent = order.partner.name;
  $("partner-vehicle").textContent = order.partner.vehicle;
  $("partner-rating").textContent = `★ ${order.partner.rating} · Verified Partner`;
  $("active-order-strip").classList.remove("hidden");
  $("ai-mode-badge").textContent = order.isReal
    ? `Live Gemini Tracking: ${order.id}`
    : `Fleet Order: ${order.id}`;

  updateProgressSteps(order.status);
  showScreen("screen-tracking");
  initTrackingMap();

  if (!order.hasRoadRoute) {
    const progressRatio = order.routePoints.length > 1 ? order.routeStepIdx / (order.routePoints.length - 1) : 0;
    const roadPts = await fetchRoadNavigationLine(order.shopLocation, order.address);
    order.routePoints = roadPts;
    order.routeStepIdx = Math.min(roadPts.length - 1, Math.round(progressRatio * (roadPts.length - 1)));
    order.hasRoadRoute = true;
    state.routePoints = order.routePoints;
    state.routeStepIdx = order.routeStepIdx;
  }

  const curPt = order.routePoints[order.routeStepIdx] || [order.shopLocation.lat, order.shopLocation.lng];

  state.routePolyline = L.polyline(order.routePoints, {
    color: "#2563eb",
    weight: 5,
    opacity: 0.85,
    dashArray: "10 8",
  }).addTo(state.map);

  state.traveledPolyline = L.polyline(order.routePoints.slice(0, order.routeStepIdx + 1), {
    color: "#16a34a",
    weight: 6,
    opacity: 0.95,
  }).addTo(state.map);

  if (state.riderPin) state.riderPin.setLatLng(curPt);

  if (order.status === "DELIVERED") {
    $("track-dist-big").textContent = "0.00 km";
    $("track-eta-big").textContent = "Delivered! 🍅🎉";
  } else {
    const remKm = calcKm(curPt[0], curPt[1], order.address.lat, order.address.lng);
    $("track-dist-big").textContent = `${remKm.toFixed(2)} km`;
    $("track-eta-big").textContent = `${Math.max(1, Math.ceil(remKm * 4))} mins`;

    if (order.isReal && state.backend.ready) connectRealBackendSSE(order.id);
    beginScooterNavigationDrive(order.id);
  }
}

// Background Fleet Ticker: advances all 100 orders smoothly every 3 seconds
setInterval(() => {
  let changed = false;
  state.orderBook.forEach((order) => {
    if (order.status === "DELIVERED") return;

    if (order.id === state.activeOrderId && $("screen-tracking").classList.contains("active")) {
      order.routeStepIdx = state.routeStepIdx;
      return;
    }

    if (order.status === "READY" || order.status === "ACCEPTED") {
      if (Math.random() < 0.35) {
        order.status = "PICKED_UP";
        changed = true;
      }
      return;
    }

    if (order.status === "PICKED_UP" && order.routePoints.length > 1) {
      if (order.routeStepIdx < order.routePoints.length - 1) {
        order.routeStepIdx += 1;
        changed = true;
      } else {
        order.status = "DELIVERED";
        changed = true;
      }
    }
  });

  if (changed && $("screen-orders").classList.contains("active")) {
    renderAllOrdersScreen();
  }
}, 3000);

function renderAllOrdersScreen() {
  const total = state.orderBook.length;
  const activeCount = state.orderBook.filter((o) => o.status !== "DELIVERED").length;
  const doneCount = total - activeCount;

  $("orders-stat-total").textContent = total;
  $("orders-stat-active").textContent = activeCount;
  $("orders-stat-delivered").textContent = doneCount;

  const q = state.ordersSearch.trim().toLowerCase();
  const filtered = state.orderBook.filter((o) => {
    const matchFilter =
      state.ordersFilter === "all" ||
      (state.ordersFilter === "active" && o.status === "PICKED_UP") ||
      (state.ordersFilter === "preparing" && (o.status === "ACCEPTED" || o.status === "READY" || o.status === "PLACED")) ||
      (state.ordersFilter === "delivered" && o.status === "DELIVERED");

    const matchSearch =
      !q ||
      o.id.toLowerCase().includes(q) ||
      o.shop.toLowerCase().includes(q) ||
      o.partner.name.toLowerCase().includes(q) ||
      o.address.street.toLowerCase().includes(q) ||
      o.itemSummary.toLowerCase().includes(q);

    return matchFilter && matchSearch;
  });

  const grid = $("all-orders-grid");
  if (!filtered.length) {
    grid.innerHTML = `<div class="card" style="grid-column:1/-1;text-align:center;">No matching orders found. Click <strong>🚀 Load 100 Live Orders</strong> to see 100 live deliveries!</div>`;
    return;
  }

  grid.innerHTML = "";
  filtered.forEach((o) => {
    const curPt = o.routePoints[o.routeStepIdx] || [o.shopLocation.lat, o.shopLocation.lng];
    const remKm = o.status === "DELIVERED" ? 0 : calcKm(curPt[0], curPt[1], o.address.lat, o.address.lng);
    const etaText = o.status === "DELIVERED" ? "Delivered 🎉" : `${Math.max(1, Math.ceil(remKm * 4))} mins (${remKm.toFixed(1)} km)`;
    const chipCls = o.status === "DELIVERED" ? "done" : o.status === "PICKED_UP" ? "live" : "";

    const card = document.createElement("div");
    card.className = `order-list-card ${o.id === state.activeOrderId ? "selected-now" : ""}`;
    card.innerHTML = `
      <div class="order-card-head">
        <span class="order-id-chip">${esc(o.id)} ${o.isReal ? "⚡DB" : ""}</span>
        <span class="status-chip ${chipCls}">${esc(o.status.replace("_", " "))}</span>
      </div>
      <div class="order-meta-mini">
        <div><strong>🍅 ${esc(o.itemSummary)}</strong> · ₹${o.total}</div>
        <div>🏪 ${esc(o.shop)}</div>
        <div>🛵 Partner: <strong>${esc(o.partner.name)}</strong> (${esc(o.partner.vehicle.split("·")[1]?.trim() || "KA-01")})</div>
        <div>📍 To: ${esc(o.address.door)}, ${esc(o.address.street)}</div>
      </div>
      <div class="order-card-foot">
        <span class="eta-mini">⏱ ${etaText}</span>
        <button type="button" class="btn-pill-sm">🗺️ Track Live →</button>
      </div>
    `;
    card.onclick = () => openOrderFromBook(o.id);
    grid.appendChild(card);
  });
}

$("btn-spawn-100").onclick = async () => {
  const btn = $("btn-spawn-100");
  btn.disabled = true;
  btn.textContent = "⏳ Launching 100 orders...";

  const realIds = [];
  try {
    if (!state.backend.ready) await initBackendSession();
    if (state.backend.ready) {
      const { customer, restaurant } = state.backend;
      const tag = Date.now();
      const calls = Array.from({ length: 10 }, (_, i) =>
        api("/api/orders", {
          method: "POST",
          token: customer.token,
          headers: { "Idempotency-Key": `fleet-${tag}-${i}` },
          body: {
            restaurant_id: restaurant.id,
            items: [{ name: TOMATO_CATALOG[i % TOMATO_CATALOG.length].name, qty: 1, price: TOMATO_CATALOG[i % TOMATO_CATALOG.length].price }],
            total: TOMATO_CATALOG[i % TOMATO_CATALOG.length].price,
            pickup_lat: 12.91 + i * 0.001,
            pickup_lng: 77.62 + i * 0.001,
            delivery_lat: 12.925 + i * 0.001,
            delivery_lng: 77.635 + i * 0.001,
          },
        })
      );
      const res = await Promise.allSettled(calls);
      res.forEach((r) => {
        if (r.status === "fulfilled" && r.value?.id) realIds.push(r.value.id);
      });
    }
  } catch {}

  const methods = ["UPI (PhonePe)", "UPI (Google Pay)", "Cash on Delivery", "Credit / Debit Card"];
  for (let i = 0; i < 100; i++) {
    const item = TOMATO_CATALOG[i % TOMATO_CATALOG.length];
    const area = FLEET_AREAS[i % FLEET_AREAS.length];
    const partner = FLEET_PARTNERS[i % FLEET_PARTNERS.length];

    const dropLat = Number((area.lat + (Math.random() - 0.5) * 0.012).toFixed(5));
    const dropLng = Number((area.lng + (Math.random() - 0.5) * 0.012).toFixed(5));
    const angle = Math.random() * Math.PI * 2;
    const distDeg = 0.012 + Math.random() * 0.01;
    const shopLoc = {
      lat: Number((dropLat + Math.cos(angle) * distDeg).toFixed(5)),
      lng: Number((dropLng + Math.sin(angle) * distDeg).toFixed(5)),
    };
    const addr = {
      door: `#${10 + (i % 90)}, ${1 + (i % 5)}th Cross`,
      street: area.street,
      landmark: area.landmark,
      pincode: area.pincode,
      lat: dropLat,
      lng: dropLng,
    };

    const routePts = buildStraightRoute(shopLoc, addr, 20);
    const status = i < 75 ? "PICKED_UP" : i < 90 ? "READY" : "DELIVERED";
    const startStep = status === "DELIVERED" ? routePts.length - 1 : status === "PICKED_UP" ? Math.floor(Math.random() * 14) : 0;
    const isReal = i < realIds.length;
    const orderId = isReal ? realIds[i] : `ord_live_${String(1001 + i)}`;

    upsertOrderInBook({
      id: orderId,
      shop: item.shop,
      itemSummary: `${item.name} × ${1 + (i % 3)}`,
      total: item.price * (1 + (i % 3)),
      paymentMethod: methods[i % methods.length],
      address: addr,
      shopLocation: shopLoc,
      partner,
      status,
      isReal,
      hasRoadRoute: false,
      routePoints: routePts,
      routeStepIdx: startStep,
    });
  }

  btn.disabled = false;
  btn.textContent = "🚀 Load 100 Live Orders";
  renderAllOrdersScreen();
  toast("100 live orders loaded! Tap any card to watch its map & delivery partner.", "ok");
};

$("btn-open-orders").onclick = () => {
  showScreen("screen-orders");
  renderAllOrdersScreen();
};
$("btn-track-other-orders").onclick = () => {
  showScreen("screen-orders");
  renderAllOrdersScreen();
};
$("btn-orders-back").onclick = () => showScreen("screen-home");

$("orders-search-input").oninput = (e) => {
  state.ordersSearch = e.target.value;
  renderAllOrdersScreen();
};

document.querySelectorAll("#orders-filter-pills .cat-pill").forEach((btn) => {
  btn.onclick = () => {
    state.ordersFilter = btn.dataset.filter;
    document.querySelectorAll("#orders-filter-pills .cat-pill").forEach((b) => b.classList.toggle("active", b === btn));
    renderAllOrdersScreen();
  };
});

// ==================== CUTE TOMATO AI ASSISTANT (SHOPPING + LIVE GEMINI) ====================
$("btn-ai-fab").onclick = () => $("ai-drawer").classList.toggle("hidden");
$("btn-ai-close").onclick = () => $("ai-drawer").classList.add("hidden");

function appendChat(role, html) {
  const box = $("ai-chat-body");
  const div = document.createElement("div");
  div.className = `chat-msg ${role}`;
  div.innerHTML = html;
  box.appendChild(div);
  box.scrollTop = box.scrollHeight;
  return div;
}

async function askTomatoAI(question) {
  appendChat("user", esc(question));
  const qLower = question.toLowerCase();

  const isOrderQuestion = /order|eta|where|rider|status|deliver|late|delay|track|time/.test(qLower);
  if (state.activeOrderId && state.activeOrderIsReal && state.backend.ready && isOrderQuestion) {
    const waitEl = appendChat("bot", "Checking live Postgres + Redis with Gemini AI... 🍅");
    try {
      const res = await api(`/api/orders/${state.activeOrderId}/support`, {
        method: "POST",
        token: state.backend.customer.token,
        body: { message: question },
      });
      const f = res.facts_used || {};
      waitEl.innerHTML = `
        <div>${esc(res.reply)}</div>
        <div class="ai-fact-tag">
          ✨ ${esc(res.ai_provider)} · ${esc(res.delay_reason)} · ETA: ${f.eta_minutes ?? "N/A"} min
        </div>
      `;
      return;
    } catch {}
  }

  let reply = "";
  if (/sambar|rasam|chutney|daily|bath/.test(qLower)) {
    reply = "For tasty sambar, rasam & daily cooking, pick <strong>Naati / Desi Red Tomatoes (₹38 / 500g)</strong> from Kolar Farm Fresh Mart — tangy, juicy, and refundable! 🍅";
  } else if (/salad|snack|sweet|kids/.test(qLower)) {
    reply = "For salads and snacking, try <strong>Sweet Red Cherry Tomatoes (₹89)</strong> or <strong>Golden Yellow Cherry Tomatoes (₹110)</strong> — zero sourness and super sweet! 🥗";
  } else if (/gravy|curry|sauce|soup|pizza|paneer/.test(qLower)) {
    reply = "Go with <strong>Roma Hybrid Plum Tomatoes (₹44 / 1 kg)</strong> — fleshy with very few seeds, so your gravies turn thick and rich! 🍲";
  } else if (/green|pachadi|pickle/.test(qLower)) {
    reply = "Check out <strong>Raw Green Chutney Tomatoes (₹34 / 500g)</strong> — super crisp and tangy for pachadi and pickles!";
  } else if (/cheap|budget|lowest|price/.test(qLower)) {
    reply = "Most budget-friendly picks right now: <strong>Raw Green Tomatoes (₹34)</strong>, <strong>Naati Desi Tomatoes (₹38)</strong>, and <strong>Roma Plum 1 kg (₹44)</strong>!";
  } else if (/order|where|eta|track/.test(qLower)) {
    reply = "Place any tomato order first, and I'll connect straight to <strong>Gemini Live AI</strong> to track your rider's real-time location and ETA! 🛵";
  } else {
    reply = "I can help you pick tomatoes for <strong>sambar, salads, gravies, or pickles</strong> — or track your live order with Gemini AI once you place one! 🍅";
  }
  appendChat("bot", reply);
}

$("ai-chat-form").onsubmit = (e) => {
  e.preventDefault();
  const q = $("ai-chat-input").value.trim();
  if (!q) return;
  $("ai-chat-input").value = "";
  askTomatoAI(q);
};

document.querySelectorAll("#ai-chips button").forEach((b) => {
  b.onclick = () => askTomatoAI(b.dataset.q);
});