import { App } from "./script.js?v=20261223";

class SiteActions {
  static registerActions(actions) {
    actions.register({
      name: "get_restaurant_state",
      description: "Read Community Tap & Pizza's menu (ids, prices, ingredients, dietary tags, allergens), the current cart with its version, the latest simulated order in this tab, today's date, and the page's hours, address, catering phone, and connected Never86'd Action Shift Kitchen Ops link. Call before answering.",
      effect: "read",
      inputSchema: { type: "object", properties: {}, additionalProperties: false },
      execute: () => App.page.getState(),
    });
    actions.register({
      name: "add_to_cart",
      description: "Call only when the visitor asks to add an item to the cart, using an id from website_get_restaurant_state. Returns the updated cart and its new version.",
      effect: "write",
      inputSchema: {
        type: "object",
        additionalProperties: false,
        required: ["id", "quantity"],
        properties: {
          id: { type: "string", enum: App.MENU.map((m) => m.id), description: "Menu item id." },
          quantity: { type: "integer", minimum: 1, maximum: 60, description: "Quantity to add." },
        },
      },
      execute: (args) => App.page.addItem(args.id, args.quantity),
    });
    actions.register({
      name: "set_cart_quantities",
      description: "Call only when the visitor asks to change or remove items in the cart. Sets exact quantity per listed id (0 removes it). Returns updated cart and version.",
      effect: "write",
      inputSchema: {
        type: "object",
        additionalProperties: false,
        required: ["items"],
        properties: {
          items: {
            type: "array",
            minItems: 1,
            maxItems: App.MENU.length,
            items: {
              type: "object",
              additionalProperties: false,
              required: ["id", "quantity"],
              properties: {
                id: { type: "string", enum: App.MENU.map((m) => m.id) },
                quantity: { type: "integer", minimum: 0, maximum: 60 },
              },
            },
          },
        },
      },
      execute: (args) => App.page.setQuantities(args.items),
    });
    actions.register({
      name: "place_demo_order",
      description: "Place a simulated carryout pickup or Fort Dodge delivery order for the items currently in the cart. Pass cart.version from website_get_restaurant_state, website_add_to_cart, or website_set_cart_quantities.",
      effect: "irreversible",
      inputSchema: {
        type: "object",
        additionalProperties: false,
        required: ["version", "customerName", "fulfillment"],
        properties: {
          version: { type: "integer", minimum: 1, description: "Current cart.version." },
          customerName: { type: "string", minLength: 1, maxLength: 80, description: "Customer or group name." },
          fulfillment: { type: "string", enum: ["pickup", "delivery"], description: "pickup or delivery." },
          address: { type: "string", maxLength: 240, description: "Required when fulfillment is delivery." },
          orderTime: { type: "string", description: "Optional HH:MM 24-hour time today, or omit for ASAP." },
        },
      },
      execute: (args) => App.page.placeOrder(args),
    });
  }
}

export const registerActions = SiteActions.registerActions;
