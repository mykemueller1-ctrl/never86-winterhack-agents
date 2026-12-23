import { App } from "./script.js?v=20261223";

class SiteActions {
  static registerActions(actions) {
    actions.register(SiteActions.readStateAction());
    actions.register(SiteActions.estimateCateringAction());
    actions.register(SiteActions.auditInvoiceAction());
    actions.register(SiteActions.updateCalculatorAction());
    actions.register(SiteActions.stageMemoAction());
  }

  static readStateAction() {
    return {
      name: "get_kitchen_ops_state",
      description: "Read all 6 benchmark plate costs (+3% waste buffer, #1 cost driver, 28%/30% target menu prices), the current invoice calculator draft and its version, the latest staged credit memo in this tab, and the page's kitchen & catering facts and partner links. Call before answering.",
      effect: "read",
      inputSchema: { type: "object", properties: {}, additionalProperties: false },
      execute: () => App.page.getState(),
    };
  }

  static estimateCateringAction() {
    return {
      name: "estimate_catering_prep",
      description: "Calculate Fort Dodge brick-deck oven cycles, pickup and delivery lead-times in minutes, weather buffer, and crew staffing recommendation for 1 to 60 pizzas under clear, rain, or winter_storm conditions. Changes nothing.",
      effect: "read",
      inputSchema: {
        type: "object",
        additionalProperties: false,
        required: ["totalPizzas", "weatherCondition"],
        properties: {
          totalPizzas: { type: "integer", minimum: 1, maximum: 60, description: "Number of pizzas in the order (1 to 60)." },
          weatherCondition: { type: "string", enum: ["clear", "rain", "winter_storm"], description: "Current weather condition." },
        },
      },
      execute: (args) => App.estimateCateringPrep(args),
    };
  }

  static auditInvoiceAction() {
    return {
      name: "audit_invoice_line",
      description: "Check any distributor invoice line for hidden pack-size shrinkflation, strict >5.0% per-unit price drift, and shorted-case potential credit without changing the page.",
      effect: "read",
      inputSchema: {
        type: "object",
        additionalProperties: false,
        required: ["itemName", "prevCasePrice", "prevPackUnits", "currCasePrice", "currPackUnits", "billedCases", "deliveredCases"],
        properties: {
          itemName: { type: "string", minLength: 1, maxLength: 80 },
          prevCasePrice: { type: "number", minimum: 0.01, maximum: 5000 },
          prevPackUnits: { type: "number", minimum: 0.1, maximum: 500 },
          currCasePrice: { type: "number", minimum: 0.01, maximum: 5000 },
          currPackUnits: { type: "number", minimum: 0.1, maximum: 500 },
          billedCases: { type: "integer", minimum: 1, maximum: 200 },
          deliveredCases: { type: "integer", minimum: 0, maximum: 200 },
        },
      },
      execute: (args) => App.computeInvoiceAudit(args),
    };
  }

  static updateCalculatorAction() {
    return {
      name: "set_invoice_calculator",
      description: "Update the visible invoice shrinkflation & shortage calculator fields on this page when the visitor asks to load specific invoice numbers into the form. Returns the new calculatorVersion and audit result.",
      effect: "write",
      inputSchema: {
        type: "object",
        additionalProperties: false,
        required: ["itemName", "prevCasePrice", "prevPackUnits", "currCasePrice", "currPackUnits", "billedCases", "deliveredCases"],
        properties: {
          itemName: { type: "string", minLength: 1, maxLength: 80 },
          prevCasePrice: { type: "number", minimum: 0.01, maximum: 5000 },
          prevPackUnits: { type: "number", minimum: 0.1, maximum: 500 },
          currCasePrice: { type: "number", minimum: 0.01, maximum: 5000 },
          currPackUnits: { type: "number", minimum: 0.1, maximum: 500 },
          billedCases: { type: "integer", minimum: 1, maximum: 200 },
          deliveredCases: { type: "integer", minimum: 0, maximum: 200 },
          repName: { type: "string", minLength: 1, maxLength: 80 },
        },
      },
      execute: (args) => App.page.updateCalculator(args),
    };
  }

  static stageMemoAction() {
    return {
      name: "stage_demo_credit_memo",
      description: "Stage a simulated supplier credit memo in this tab's ledger for the current invoice calculator numbers. Pass calculatorVersion from website_get_kitchen_ops_state or website_set_invoice_calculator.",
      effect: "irreversible",
      inputSchema: {
        type: "object",
        additionalProperties: false,
        required: ["version", "repName"],
        properties: {
          version: { type: "integer", minimum: 1, description: "Current calculatorVersion." },
          repName: { type: "string", minLength: 1, maxLength: 80, description: "Distributor rep name." },
        },
      },
      execute: (args) => App.page.stageMemo(args),
    };
  }
}

export const registerActions = SiteActions.registerActions;
