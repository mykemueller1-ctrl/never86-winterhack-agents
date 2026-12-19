import { App } from "../script.js";
import { trustedHtml } from "../runtime/trusted-types.js";

class BridgeActions {
  static CALLERS = ["*"];
  static PAGE = new URL("../index.html", import.meta.url).href;

  static registerActions(actions) {
    actions.register({
      name: "get_kitchen_ops_state",
      description: "Read Never86'd Action Shift's public benchmark plate costs (+3% waste buffer, #1 cost driver, 28%/30% target prices) and public kitchen, oven, labor, and partner facts. Changes nothing.",
      effect: "read",
      availability: "bridge",
      callerOrigins: BridgeActions.CALLERS,
      inputSchema: { type: "object", properties: {}, additionalProperties: false },
      execute: BridgeActions.readPublicState,
    });
    actions.register({
      name: "estimate_catering_prep",
      description: "Calculate Fort Dodge brick-deck oven cycles, pickup and delivery lead-times in minutes, weather buffer, and crew staffing recommendation for 1 to 60 pizzas under clear, rain, or winter_storm conditions.",
      effect: "read",
      availability: "bridge",
      callerOrigins: BridgeActions.CALLERS,
      inputSchema: {
        type: "object",
        additionalProperties: false,
        required: ["totalPizzas", "weatherCondition"],
        properties: {
          totalPizzas: { type: "integer", minimum: 1, maximum: 60 },
          weatherCondition: { type: "string", enum: ["clear", "rain", "winter_storm"] },
        },
      },
      execute: (args) => App.estimateCateringPrep(args),
    });
    actions.register({
      name: "audit_invoice_line",
      description: "Check a distributor invoice line for hidden pack-size shrinkflation, >5.0% per-unit price drift, and shorted-case potential credit.",
      effect: "read",
      availability: "bridge",
      callerOrigins: BridgeActions.CALLERS,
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
    });
  }

  static async readPublicState() {
    const page = await BridgeActions.readPage(BridgeActions.PAGE);
    return {
      today: new Date().toISOString().slice(0, 10),
      plates: App.allPlates(),
      pageFacts: App.factsIn(page),
    };
  }

  static async readPage(url) {
    if (typeof DOMParser === "undefined") {
      throw new Error("Reading the site's page needs a browser.");
    }
    const response = await fetch(url);
    if (!response.ok) {
      throw new Error(`The site's page answered ${response.status}.`);
    }
    const page = new DOMParser().parseFromString(trustedHtml(await response.text()), "text/html");
    const base = page.createElement("base");
    base.href = url;
    page.head.prepend(base);
    return page;
  }
}

export const registerActions = BridgeActions.registerActions;
