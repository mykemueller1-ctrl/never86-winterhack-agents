# Action Shift Loading-Dock Voice AI Hotline (Twilio ConversationRelay)

Hands-free kitchen speakerphone hotline built with **Twilio ConversationRelay** (`<Connect><ConversationRelay interruptible="true" ... /></Connect>` over WebSockets) for busy 1 to 5 location restaurant operators receiving morning foodservice deliveries.

## Features
- **Spoken Pack-Shrinkflation Gate (`>5.0%` threshold):** Compare prior vs. current case weight and price hands-free before signing the driver's invoice.
- **Shorted-Case Credit Callout:** Compute exact dollar credit memos when billed cases exceed delivered cases.
- **Loaded Shift Payroll Check (`+14%` modeled burden):** Check end-of-shift clock-in wages against net sales with explicit epistemic honesty.
- **Native Kitchen Barge-In:** `interruptible="true"` lets cooks interrupt mid-prompt during noisy rush prep.

## Quickstart & Verification
```bash
python test_hotline.py
python hotline_server.py
```
Expose port `8090` via HTTPS tunnel and point your Twilio Voice webhook (`POST /twiml`) to `https://<your-host>/twiml`.

Licensed under the [MIT License](../LICENSE).
