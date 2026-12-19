"""Verification suite for Action Shift Twilio ConversationRelay Voice Hotline."""

import json
from hotline_server import build_conversation_relay_twiml, handle_relay_frame, solve_voice_turn


def test_all() -> None:
    twiml = build_conversation_relay_twiml("wss://hotline.never86.example/ws")
    assert "<ConversationRelay" in twiml and 'interruptible="true"' in twiml

    r1 = handle_relay_frame(json.dumps({
        "type": "prompt",
        "voicePrompt": "Mozzarella was $84 for 30 lb last week and $92.40 for 28 lb today, and pepperoni was billed 3 received 2 at $68",
    }))
    assert r1 and r1["type"] == "text" and r1["last"] is True
    assert "17.9 percent" in r1["token"] and "68.00 dollar credit" in r1["token"]

    r2 = solve_voice_turn("We are at $3,500 in sales and $1,280 in clock-in wages")
    assert r2["intent"] == "shift_labor" and r2["loaded_pct"] == 41.7

    r3 = solve_voice_turn("dough 0.72 mozzarella 2.18 pepperoni 1.36 sauce 0.44")
    assert r3["intent"] == "plate_cost" and r3["loaded_cost"] == 4.84
    print("TWILIO VOICE HOTLINE TESTS: 4/4 PASSED")


if __name__ == "__main__":
    test_all()
