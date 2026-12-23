// Community Tap & Pizza interactive storefront & shared ordering logic.
export class App {
  static MENU = [
    {
      id: "tap_pepperoni_honey",
      name: '14" Cup-and-Char Pepperoni & Hot Honey',
      price: 1700,
      ingredients: "House dough, crushed plum tomato sauce, whole-milk mozzarella, cup-and-char pepperoni, hot honey, pecorino",
      dietary: "Contains meat",
      allergens: "Wheat, milk",
    },
    {
      id: "fort_dodge_supreme",
      name: '14" Smokeworx Butcher Block Supreme',
      price: 1950,
      ingredients: "House dough, tomato sauce, mozzarella, Italian sausage, smoked bacon, pepperoni, green peppers, red onion",
      dietary: "Contains meat",
      allergens: "Wheat, milk",
    },
    {
      id: "prairie_gf_garden",
      name: '12" Cauliflower Crust Prairie Garden',
      price: 1650,
      ingredients: "Certified gluten-free cauliflower crust, tomato sauce, mozzarella, roasted mushrooms, green peppers, red onion, black olives",
      dietary: "Vegetarian · Gluten-free",
      allergens: "Milk",
    },
    {
      id: "fire_roasted_marinara",
      name: '14" Fire-Roasted Veggie Marinara',
      price: 1550,
      ingredients: "House dough, crushed tomato, roasted garlic, bell peppers, mushrooms, baby spinach, extra-virgin olive oil (no cheese)",
      dietary: "Vegan · Lactose-free · Made without dairy",
      allergens: "Wheat",
    },
    {
      id: "garlic_breadsticks",
      name: "Baker Boy Garlic Herb Breadsticks (6 ct)",
      price: 750,
      ingredients: "Warm hearth-baked breadsticks, garlic herb butter glaze, side marinara",
      dietary: "Vegetarian",
      allergens: "Wheat, milk",
    },
    {
      id: "smokeworx_wings",
      name: "Smoked Dry-Rub Jumbo Wings (1 lb)",
      price: 1350,
      ingredients: "1 lb hickory-smoked jumbo wings, house dry rub (zero breading), optional ranch cup on side",
      dietary: "Gluten-free & dairy-free without ranch cup",
      allergens: "Egg, milk (in side ranch cup only)",
    },
  ];

  static FACTS = {
    demo: "demo-note",
    sizeAndFees: "menu-note",
    dietaryAndKitchen: "kitchen-note",
    delivery: "delivery-option",
    orderTimes: "order-time-note",
    addressAndPhone: "visit-note",
    openingHours: "opening-hours",
    kitchenOpsPartner: "around-note",
  };

  static TIME = /^([01]\d|2[0-3]):[0-5]\d$/;
  static page = null;

  constructor() {
    this.cart = new Map();
    this.version = 0;
    this.activeFilter = "all";
    this.latestOrder = null;
    this.form = document.querySelector("#checkout-form");
    this.nameField = document.querySelector("#customer-name");
    this.fulfillment = document.querySelector("#fulfillment");
    this.address = document.querySelector("#address");
    this.timeField = document.querySelector("#order-time");
    this.cartList = document.querySelector("#cart-items");
    this.confirmation = document.querySelector("#confirmation");
    this.confirmDialog = document.querySelector("#order-confirm-dialog");
    this.pendingOrderArgs = null;
  }

  static money(cents) {
    return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(cents / 100);
  }

  static plain(text) {
    return String(text || "").replace(/\s+/g, " ").trim();
  }

  static findItem(id) {
    return App.MENU.find((m) => m.id === id) || null;
  }

  static refusal(reason, field) {
    return { ok: false, reason, field };
  }

  static today() {
    const d = new Date();
    return {
      date: d.toISOString().slice(0, 10),
      dayOfWeek: d.toLocaleDateString("en-US", { weekday: "long" }),
    };
  }

  static menuState() {
    return App.MENU.map((m) => ({
      id: m.id,
      name: m.name,
      price: App.money(m.price),
      priceCents: m.price,
      ingredients: m.ingredients,
      dietary: m.dietary,
      allergens: m.allergens,
    }));
  }

  static factsIn(doc) {
    const out = {};
    for (const [key, id] of Object.entries(App.FACTS)) {
      const el = doc.querySelector(`#${id}`);
      if (!el) continue;
      const links = Array.from(el.querySelectorAll("a")).map((a) => ({ text: App.plain(a.textContent), href: a.href }));
      out[key] = links.length ? { text: App.plain(el.textContent), links } : App.plain(el.textContent);
    }
    return out;
  }

  catalogIds() {
    return App.MENU.map((m) => m.id);
  }

  start() {
    if (this.fulfillment) {
      this.fulfillment.addEventListener("change", () => this.updateFulfillment());
    }
    const filterButtons = Array.from(document.querySelectorAll("#menu-filters .filter-btn"));
    for (const btn of filterButtons) {
      btn.addEventListener("click", () => {
        this.activeFilter = btn.dataset.filter || "all";
        for (const b of filterButtons) {
          const isActive = b === btn;
          b.classList.toggle("active", isActive);
          b.setAttribute("aria-pressed", String(isActive));
        }
        this.renderMenu();
      });
    }
    if (this.form) {
      this.form.addEventListener("submit", (e) => {
        e.preventDefault();
        const args = {
          version: this.version,
          customerName: this.nameField.value,
          fulfillment: this.fulfillment.value,
          address: this.address.value,
          orderTime: this.timeField.value,
        };
        const check = this.checkOrder(args);
        if (!check.ok) {
          const status = document.querySelector("#cart-status");
          if (status) status.textContent = check.reason;
          alert(check.reason);
          return;
        }
        if (this.confirmDialog && typeof this.confirmDialog.showModal === "function") {
          this.pendingOrderArgs = args;
          document.querySelector("#order-dialog-summary").textContent =
            `${check.name} · ${check.destination} · Today, ${check.when}`;
          const ul = document.querySelector("#order-dialog-items");
          ul.textContent = "";
          for (const line of check.items) {
            const li = document.createElement("li");
            li.textContent = `${line.quantity} × ${line.name} (${line.lineTotal})`;
            ul.append(li);
          }
          document.querySelector("#order-dialog-total").textContent = `Simulated Total: ${check.total}`;
          this.confirmDialog.showModal();
          return;
        }
        this.completeOrderSubmit(args);
      });
    }
    const cancelBtn = document.querySelector("#order-dialog-cancel");
    if (cancelBtn && this.confirmDialog) {
      cancelBtn.addEventListener("click", () => {
        this.pendingOrderArgs = null;
        this.confirmDialog.close();
      });
    }
    const confirmBtn = document.querySelector("#order-dialog-confirm");
    if (confirmBtn && this.confirmDialog) {
      confirmBtn.addEventListener("click", () => {
        const args = this.pendingOrderArgs;
        this.pendingOrderArgs = null;
        this.confirmDialog.close();
        if (args) this.completeOrderSubmit(args);
      });
    }
    this.renderMenu();
    this.renderCart();
    this.updateFulfillment();
  }

  completeOrderSubmit(args) {
    const res = this.placeOrder(args);
    if (res.ok && this.confirmation) {
      this.form.reset();
      this.updateFulfillment();
      this.confirmation.focus();
    }
  }

  updateFulfillment() {
    if (!this.fulfillment || !this.address) return;
    const isDelivery = this.fulfillment.value === "delivery";
    const wrap = document.querySelector("#delivery-fields");
    if (wrap) wrap.hidden = !isDelivery;
    this.address.disabled = !isDelivery;
    this.address.required = isDelivery;
  }

  renderMenu() {
    const box = document.querySelector("#menu-items");
    if (!box) return;
    box.textContent = "";
    const filtered = App.MENU.filter((item) => {
      if (this.activeFilter === "all") return true;
      return item.dietary.toLowerCase().includes(this.activeFilter);
    });
    for (const item of filtered) {
      const card = document.createElement("div");
      card.className = "menu-card";
      const left = document.createElement("div");
      const h3 = document.createElement("h3");
      h3.textContent = `${item.name} · ${App.money(item.price)}`;
      const badge = document.createElement("span");
      badge.className = "badge-pill";
      badge.textContent = item.dietary;
      const pIng = document.createElement("p");
      pIng.textContent = item.ingredients;
      const pAll = document.createElement("p");
      pAll.textContent = `Allergens: ${item.allergens}`;
      left.append(h3, badge, pIng, pAll);

      const btn = document.createElement("button");
      btn.type = "button";
      btn.textContent = "Add";
      btn.setAttribute("aria-label", `Add ${item.name} to order`);
      btn.addEventListener("click", () => this.addItem(item.id, 1));
      card.append(left, btn);
      box.append(card);
    }
  }

  cartSnapshot() {
    const items = [];
    let totalCents = 0;
    for (const [id, quantity] of this.cart.entries()) {
      const item = App.findItem(id);
      if (!item || quantity <= 0) continue;
      const lineCents = item.price * quantity;
      totalCents += lineCents;
      items.push({
        id: item.id,
        name: item.name,
        quantity,
        unitPrice: App.money(item.price),
        lineTotal: App.money(lineCents),
      });
    }
    return {
      version: this.version,
      items,
      total: App.money(totalCents),
      totalCents,
    };
  }

  renderCart() {
    if (!this.cartList) return;
    const snap = this.cartSnapshot();
    this.cartList.textContent = "";
    const empty = document.querySelector("#empty-cart");
    const placeBtn = document.querySelector("#place-order");
    const totalEl = document.querySelector("#cart-total");
    if (empty) empty.hidden = snap.items.length > 0;
    if (placeBtn) placeBtn.disabled = snap.items.length === 0;
    if (totalEl) totalEl.textContent = snap.total;

    for (const line of snap.items) {
      const li = document.createElement("li");
      const span = document.createElement("span");
      span.textContent = `${line.quantity} × ${line.name} (${line.lineTotal})`;
      const ctrls = document.createElement("span");
      ctrls.className = "cart-controls";
      const minus = document.createElement("button");
      minus.type = "button";
      minus.textContent = "-";
      minus.setAttribute("aria-label", `Remove one ${line.name}`);
      minus.addEventListener("click", () => this.setQuantities([{ id: line.id, quantity: line.quantity - 1 }]));
      const plus = document.createElement("button");
      plus.type = "button";
      plus.textContent = "+";
      plus.setAttribute("aria-label", `Add one more ${line.name}`);
      plus.addEventListener("click", () => this.addItem(line.id, 1));
      ctrls.append(minus, plus);
      li.append(span, ctrls);
      this.cartList.append(li);
    }
  }

  getState() {
    return {
      today: App.today(),
      menu: App.menuState(),
      cart: this.cartSnapshot(),
      latestDemoOrder: this.latestOrder,
      pageFacts: typeof document !== "undefined" ? App.factsIn(document) : {},
    };
  }

  addItem(id, quantity) {
    const item = App.findItem(id);
    if (!item) return App.refusal(`Unknown menu item id "${id}".`, "id");
    if (!Number.isInteger(quantity) || quantity < 1 || quantity > 60) {
      return App.refusal("Quantity to add must be a whole number from 1 to 60.", "quantity");
    }
    const nextQty = (this.cart.get(id) || 0) + quantity;
    if (nextQty > 60) return App.refusal("Orders over 60 of an item require calling 515-576-8686 directly.", "quantity");
    this.cart.set(id, nextQty);
    this.version += 1;
    this.renderCart();
    return { ok: true, cart: this.cartSnapshot() };
  }

  setQuantities(lines) {
    if (!Array.isArray(lines) || lines.length === 0) {
      return App.refusal("Provide at least one item line to update.", "items");
    }
    for (const line of lines) {
      if (!line || !App.findItem(line.id)) return App.refusal(`Unknown menu item id "${line?.id}".`, "items");
      if (!Number.isInteger(line.quantity) || line.quantity < 0 || line.quantity > 60) {
        return App.refusal("Each quantity must be a whole number from 0 to 60.", "items");
      }
    }
    for (const line of lines) {
      if (line.quantity === 0) this.cart.delete(line.id);
      else this.cart.set(line.id, line.quantity);
    }
    this.version += 1;
    this.renderCart();
    return { ok: true, cart: this.cartSnapshot() };
  }

  checkOrder(args) {
    const snap = this.cartSnapshot();
    if (snap.items.length === 0) return App.refusal("Your cart is empty. Add menu items before placing a simulated order.", "version");
    if (!args || args.version !== this.version) {
      return App.refusal("Your cart changed since it was last read. Read website_get_restaurant_state again before confirming.", "version");
    }
    const name = App.plain(args.customerName);
    if (!name) return App.refusal("Enter a customer or group name for the order.", "customerName");
    const fulfillment = args.fulfillment;
    if (fulfillment !== "pickup" && fulfillment !== "delivery") {
      return App.refusal("Fulfillment must be pickup or delivery.", "fulfillment");
    }
    const addr = App.plain(args.address || "");
    if (fulfillment === "delivery" && addr.length < 5) {
      return App.refusal("Provide a Fort Dodge street address for delivery.", "address");
    }
    const whenRaw = App.plain(args.orderTime || "");
    if (whenRaw && !App.TIME.test(whenRaw)) {
      return App.refusal("Order time must be HH:MM in 24-hour format (such as 18:00), or blank for ASAP.", "orderTime");
    }
    return {
      ok: true,
      name,
      fulfillment,
      destination: fulfillment === "delivery" ? `Delivery to ${addr}` : "Carryout pickup in Fort Dodge",
      when: whenRaw || "As soon as possible",
      items: snap.items,
      total: snap.total,
    };
  }

  placeOrder(args) {
    const check = this.checkOrder(args);
    if (!check.ok) return check;
    const orderNumber = `CTAP-${1040 + this.version}`;
    this.latestOrder = {
      orderNumber,
      customerName: check.name,
      destination: check.destination,
      when: check.when,
      items: check.items,
      total: check.total,
    };
    this.cart.clear();
    this.version += 1;
    this.renderCart();
    if (this.confirmation) {
      document.querySelector("#order-summary").textContent =
        `Ticket ${orderNumber} for ${check.name} · ${check.destination} · Today, ${check.when}`;
      const ul = document.querySelector("#order-items");
      ul.textContent = "";
      for (const line of check.items) {
        const li = document.createElement("li");
        li.textContent = `${line.quantity} × ${line.name} (${line.lineTotal})`;
        ul.append(li);
      }
      document.querySelector("#order-total").textContent = `Simulated Total: ${check.total}`;
      this.confirmation.hidden = false;
    }
    return { ok: true, order: this.latestOrder, cart: this.cartSnapshot() };
  }
}

if (typeof document !== "undefined") {
  App.page = new App();
  App.page.start();
}
