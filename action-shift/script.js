// Action Shift Kitchen Ops interactive workbench & shared business logic.
export class App {
  static PLATES = [
    {
      id: "tap_pepperoni_honey",
      name: '14" Cup-and-Char Pepperoni & Hot Honey',
      menuPriceCents: 1700,
      rawCostCents: 518,
      topDriver: "7.5 oz Whole-milk mozzarella ($2.18)",
    },
    {
      id: "fort_dodge_supreme",
      name: '14" Smokeworx Butcher Block Supreme',
      menuPriceCents: 1950,
      rawCostCents: 612,
      topDriver: "House sausage, bacon & pepperoni ($2.64)",
    },
    {
      id: "prairie_gf_garden",
      name: '12" Cauliflower Crust Prairie Garden (GF)',
      menuPriceCents: 1650,
      rawCostCents: 495,
      topDriver: "Certified gluten-free cauliflower crust ($2.15)",
    },
    {
      id: "fire_roasted_marinara",
      name: '14" Fire-Roasted Veggie Marinara (Vegan)',
      menuPriceCents: 1550,
      rawCostCents: 382,
      topDriver: "Roasted bell peppers, mushrooms & olive oil ($1.58)",
    },
    {
      id: "garlic_breadsticks",
      name: "Baker Boy Garlic Herb Breadsticks (6 ct)",
      menuPriceCents: 750,
      rawCostCents: 184,
      topDriver: "Dough & garlic herb butter ($1.12)",
    },
    {
      id: "smokeworx_wings",
      name: "Smoked Dry-Rub Jumbo Wings (1 lb)",
      menuPriceCents: 1350,
      rawCostCents: 428,
      topDriver: "1 lb jumbo party wings ($3.65)",
    },
  ];

  static FACTS = {
    demo: "demo-note",
    platesRule: "plates-note",
    cateringAndLaborRule: "catering-note",
    invoiceGateRule: "auditor-rule",
    partners: "partner-note",
  };

  static page = null;

  constructor() {
    this.version = 1;
    this.latestMemo = null;
    this.draft = {
      itemName: "Whole-Milk Mozzarella Case",
      prevCasePrice: 84.0,
      prevPackUnits: 30.0,
      currCasePrice: 92.4,
      currPackUnits: 28.0,
      billedCases: 3,
      deliveredCases: 2,
      repName: "Midwest Foodservice Rep",
    };
    this.form = document.querySelector("#audit-form");
    this.preview = document.querySelector("#audit-preview");
    this.memoBox = document.querySelector("#memo-confirmation");
    this.cateringForm = document.querySelector("#catering-form");
    this.cateringPreview = document.querySelector("#catering-preview");
    this.confirmDialog = document.querySelector("#memo-confirm-dialog");
    this.pendingMemoArgs = null;
  }

  static money(cents) {
    return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(cents / 100);
  }

  static plain(text) {
    return String(text || "").replace(/\s+/g, " ").trim();
  }

  static plateMetrics(plate) {
    const wasteCents = Math.round(plate.rawCostCents * 0.03);
    const loadedCents = plate.rawCostCents + wasteCents;
    const foodCostPct = Number(((loadedCents / plate.menuPriceCents) * 100).toFixed(1));
    const target30 = App.money(Math.round(loadedCents / 0.30));
    const target28 = App.money(Math.round(loadedCents / 0.28));
    return {
      id: plate.id,
      name: plate.name,
      rawCost: App.money(plate.rawCostCents),
      wasteBuffer: App.money(wasteCents),
      loadedCost: App.money(loadedCents),
      loadedCostCents: loadedCents,
      menuPrice: App.money(plate.menuPriceCents),
      foodCostPct,
      status: foodCostPct > 30.0 ? "OVER 30% TARGET" : "ON TARGET",
      targetPrice30Pct: target30,
      targetPrice28Pct: target28,
      topDriver: plate.topDriver,
    };
  }

  static allPlates() {
    return App.PLATES.map(App.plateMetrics);
  }

  static computeInvoiceAudit(args) {
    const itemName = App.plain(args.itemName);
    const prevCasePrice = Number(args.prevCasePrice);
    const prevPackUnits = Number(args.prevPackUnits);
    const currCasePrice = Number(args.currCasePrice);
    const currPackUnits = Number(args.currPackUnits);
    const billedCases = Number.isInteger(args.billedCases) ? args.billedCases : Number(args.billedCases);
    const deliveredCases = Number.isInteger(args.deliveredCases) ? args.deliveredCases : Number(args.deliveredCases);

    if (!itemName) return { ok: false, reason: "Enter an ingredient or SKU name.", field: "itemName" };
    if (!(prevCasePrice > 0 && currCasePrice > 0)) return { ok: false, reason: "Case prices must be greater than $0.", field: "currCasePrice" };
    if (!(prevPackUnits > 0 && currPackUnits > 0)) return { ok: false, reason: "Pack weights must be greater than 0.", field: "currPackUnits" };
    if (!Number.isInteger(billedCases) || billedCases < 1 || billedCases > 200) return { ok: false, reason: "Billed cases must be a whole number from 1 to 200.", field: "billedCases" };
    if (!Number.isInteger(deliveredCases) || deliveredCases < 0 || deliveredCases > billedCases) {
      return { ok: false, reason: "Delivered cases must be between 0 and billed cases.", field: "deliveredCases" };
    }

    const prevUnit = prevCasePrice / prevPackUnits;
    const currUnit = currCasePrice / currPackUnits;
    const unitPctChange = Number((((currUnit - prevUnit) / prevUnit) * 100).toFixed(2));
    const overFivePctGate = unitPctChange > 5.0001;
    const packShrunk = currPackUnits < prevPackUnits;
    const shortedCases = billedCases - deliveredCases;
    const potentialShortageCredit = Number((shortedCases * currCasePrice).toFixed(2));

    return {
      ok: true,
      itemName,
      prevUnitCost: `$${prevUnit.toFixed(2)}/lb`,
      currUnitCost: `$${currUnit.toFixed(2)}/lb`,
      unitPctChange,
      priceGateStatus: overFivePctGate ? "ALERT (>5.0% contract gate)" : "WITHIN 5.0% GATE",
      packShrinkDetected: packShrunk,
      shortedCases,
      potentialShortageCredit: `$${potentialShortageCredit.toFixed(2)}`,
      potentialShortageCreditDollars: potentialShortageCredit,
    };
  }

  static estimateCateringPrep(args) {
    const count = Number(args.totalPizzas);
    const wx = String(args.weatherCondition || "clear").toLowerCase();
    if (!Number.isInteger(count) || count < 1 || count > 60) {
      return { ok: false, reason: "Catering estimator supports 1 to 60 pizzas per batch order (larger events require calling 515-576-8686 a day ahead).", field: "totalPizzas" };
    }
    if (!["clear", "rain", "winter_storm"].includes(wx)) {
      return { ok: false, reason: "weatherCondition must be clear, rain, or winter_storm.", field: "weatherCondition" };
    }
    const ovenCycles = Math.ceil(count / 16);
    const bakeMinutes = ovenCycles * 12;
    const prepAndBoxMinutes = 20;
    const weatherBuffer = wx === "winter_storm" ? 25 : (wx === "rain" ? 12 : 0);
    const totalPickupMinutes = prepAndBoxMinutes + bakeMinutes;
    const totalDeliveryMinutes = totalPickupMinutes + 15 + weatherBuffer;
    const recommendedCrewNote = count >= 10 || wx === "winter_storm"
      ? "Assign 1 dedicated expo/boxing closer and shift 1 FOH server to carryout/delivery staging."
      : "Standard make-line crew handles this order with zero extra labor hours.";

    return {
      ok: true,
      totalPizzas: count,
      weatherCondition: wx,
      ovenCyclesNeeded: ovenCycles,
      estimatedPickupLeadMinutes: totalPickupMinutes,
      estimatedDeliveryLeadMinutes: totalDeliveryMinutes,
      weatherBufferMinutes: weatherBuffer,
      recommendedCrewNote,
    };
  }

  static factsIn(doc) {
    const out = {};
    for (const [key, id] of Object.entries(App.FACTS)) {
      const el = doc.querySelector(`#${id}`);
      if (!el) continue;
      const links = Array.from(el.querySelectorAll("a")).map(a => ({ text: App.plain(a.textContent), href: a.href }));
      out[key] = links.length ? { text: App.plain(el.textContent), links } : App.plain(el.textContent);
    }
    return out;
  }

  start() {
    const tbody = document.querySelector("#plates-tbody");
    if (tbody) {
      tbody.textContent = "";
      for (const p of App.allPlates()) {
        const tr = document.createElement("tr");
        for (const val of [p.name, p.loadedCost, p.menuPrice, `${p.foodCostPct}% (${p.status})`, p.targetPrice30Pct, p.targetPrice28Pct, p.topDriver]) {
          const td = document.createElement("td");
          td.textContent = val;
          tr.append(td);
        }
        tbody.append(tr);
      }
    }
    if (this.cateringForm) {
      this.cateringForm.addEventListener("submit", (e) => {
        e.preventDefault();
        this.renderCateringPreview();
      });
      this.cateringForm.addEventListener("input", () => this.renderCateringPreview());
      this.renderCateringPreview();
    }
    if (this.form) {
      this.form.addEventListener("input", () => this.syncFromForm());
      this.form.addEventListener("submit", (e) => {
        e.preventDefault();
        this.syncFromForm();
        const args = { version: this.version, repName: this.draft.repName };
        const check = this.checkMemo(args);
        if (!check.ok) {
          if (this.preview) this.preview.textContent = `Cannot stage memo: ${check.reason}`;
          return;
        }
        if (this.confirmDialog && typeof this.confirmDialog.showModal === "function") {
          this.pendingMemoArgs = args;
          document.querySelector("#memo-dialog-summary").textContent =
            `${check.repName} · ${check.audit.itemName} · Potential credit: ${check.audit.potentialShortageCredit}`;
          document.querySelector("#memo-dialog-note").textContent =
            `Unit cost: ${check.audit.prevUnitCost} to ${check.audit.currUnitCost} (${check.audit.unitPctChange >= 0 ? "+" : ""}${check.audit.unitPctChange}%) · Shorted cases: ${check.audit.shortedCases}`;
          this.confirmDialog.showModal();
          return;
        }
        const res = this.stageMemo(args);
        if (res.ok && this.memoBox) this.memoBox.focus();
      });
    }
    const cancelMemoBtn = document.querySelector("#memo-dialog-cancel");
    if (cancelMemoBtn && this.confirmDialog) {
      cancelMemoBtn.addEventListener("click", () => {
        this.pendingMemoArgs = null;
        this.confirmDialog.close();
      });
    }
    const confirmMemoBtn = document.querySelector("#memo-dialog-confirm");
    if (confirmMemoBtn && this.confirmDialog) {
      confirmMemoBtn.addEventListener("click", () => {
        const args = this.pendingMemoArgs;
        this.pendingMemoArgs = null;
        this.confirmDialog.close();
        if (args) {
          const res = this.stageMemo(args);
          if (res.ok && this.memoBox) this.memoBox.focus();
        }
      });
    }
    this.renderAuditPreview();
  }

  renderCateringPreview() {
    if (!this.cateringForm || !this.cateringPreview) return;
    const totalPizzas = Number(this.cateringForm.elements.totalPizzas.value);
    const weatherCondition = this.cateringForm.elements.weatherCondition.value;
    const res = App.estimateCateringPrep({ totalPizzas, weatherCondition });
    if (!res.ok) {
      this.cateringPreview.textContent = `Check input: ${res.reason}`;
      return;
    }
    this.cateringPreview.textContent =
      `${res.totalPizzas} pizzas (${res.weatherCondition.replace("_", " ")}): ${res.ovenCyclesNeeded} oven cycle(s) · ` +
      `Pickup ready in ${res.estimatedPickupLeadMinutes} min · Delivery ready in ${res.estimatedDeliveryLeadMinutes} min ` +
      `(weather buffer +${res.weatherBufferMinutes} min). ${res.recommendedCrewNote}`;
  }

  syncFromForm() {
    if (!this.form) return;
    this.draft = {
      itemName: this.form.elements.itemName.value,
      prevCasePrice: Number(this.form.elements.prevCasePrice.value),
      prevPackUnits: Number(this.form.elements.prevPackUnits.value),
      currCasePrice: Number(this.form.elements.currCasePrice.value),
      currPackUnits: Number(this.form.elements.currPackUnits.value),
      billedCases: Number(this.form.elements.billedCases.value),
      deliveredCases: Number(this.form.elements.deliveredCases.value),
      repName: this.form.elements.repName.value,
    };
    this.version += 1;
    this.renderAuditPreview();
  }

  writeDraftToForm() {
    if (!this.form) return;
    this.form.elements.itemName.value = this.draft.itemName;
    this.form.elements.prevCasePrice.value = String(this.draft.prevCasePrice);
    this.form.elements.prevPackUnits.value = String(this.draft.prevPackUnits);
    this.form.elements.currCasePrice.value = String(this.draft.currCasePrice);
    this.form.elements.currPackUnits.value = String(this.draft.currPackUnits);
    this.form.elements.billedCases.value = String(this.draft.billedCases);
    this.form.elements.deliveredCases.value = String(this.draft.deliveredCases);
    this.form.elements.repName.value = this.draft.repName;
  }

  renderAuditPreview() {
    if (!this.preview) return;
    const audit = App.computeInvoiceAudit(this.draft);
    if (!audit.ok) {
      this.preview.textContent = `Check input: ${audit.reason}`;
      return;
    }
    this.preview.textContent =
      `${audit.itemName}: ${audit.prevUnitCost} -> ${audit.currUnitCost} (${audit.unitPctChange >= 0 ? "+" : ""}${audit.unitPctChange}% | ${audit.priceGateStatus})` +
      ` · Shorted cases: ${audit.shortedCases} (Potential credit: ${audit.potentialShortageCredit}).`;
  }

  getState() {
    return {
      today: new Date().toISOString().slice(0, 10),
      plates: App.allPlates(),
      calculatorVersion: this.version,
      currentInvoiceDraft: { ...this.draft },
      currentInvoiceAudit: App.computeInvoiceAudit(this.draft),
      latestStagedMemo: this.latestMemo,
      pageFacts: typeof document !== "undefined" ? App.factsIn(document) : {},
    };
  }

  updateCalculator(args) {
    const candidate = {
      ...this.draft,
      ...args,
    };
    const check = App.computeInvoiceAudit(candidate);
    if (!check.ok) return check;
    this.draft = candidate;
    this.version += 1;
    this.writeDraftToForm();
    this.renderAuditPreview();
    return {
      ok: true,
      calculatorVersion: this.version,
      currentInvoiceDraft: { ...this.draft },
      audit: check,
    };
  }

  checkMemo(args) {
    if (!args || args.version !== this.version) {
      return { ok: false, reason: "The invoice calculator changed. Read website_get_kitchen_ops_state first so you confirm the current numbers.", field: "version" };
    }
    const repName = App.plain(args.repName || this.draft.repName);
    if (!repName) {
      return { ok: false, reason: "Provide the distributor rep name before staging a credit memo.", field: "repName" };
    }
    const audit = App.computeInvoiceAudit(this.draft);
    if (!audit.ok) return audit;
    if (audit.shortedCases === 0 && audit.unitPctChange <= 5.0001) {
      return { ok: false, reason: "This invoice has zero shorted cases and is within the 5.0% price gate, so no credit memo is needed.", field: "deliveredCases" };
    }
    return {
      ok: true,
      repName,
      audit,
    };
  }

  stageMemo(args) {
    const check = this.checkMemo(args);
    if (!check.ok) return check;
    const code = `N86-CR-${100 + this.version}`;
    const note = `Hi ${check.repName}, on today's ${check.audit.itemName} drop (ref ${code}), please confirm our ${check.audit.potentialShortageCredit} potential shortage credit (${check.audit.shortedCases} case short) and review the ${check.audit.unitPctChange}% per-lb unit jump (${check.audit.prevUnitCost} to ${check.audit.currUnitCost}) before the 4:00 PM cutoff.`;
    this.latestMemo = {
      reference: code,
      repName: check.repName,
      itemName: check.audit.itemName,
      potentialCredit: check.audit.potentialShortageCredit,
      unitPctChange: check.audit.unitPctChange,
      supplierMessage: note,
    };
    this.version += 1;
    if (this.memoBox) {
      document.querySelector("#memo-summary").textContent =
        `Reference ${code} for ${check.repName} · ${check.audit.itemName} · Potential shortage credit: ${check.audit.potentialShortageCredit}`;
      document.querySelector("#memo-text").textContent = note;
      this.memoBox.hidden = false;
    }
    return {
      ok: true,
      stagedMemo: this.latestMemo,
      newCalculatorVersion: this.version,
    };
  }
}

if (typeof document !== "undefined") {
  App.page = new App();
  App.page.start();
}
