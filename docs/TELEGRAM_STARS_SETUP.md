# Telegram Stars: Secure Supplies setup and revenue path

## Verified starting point

On 8 December 2026, the connected Telegram Bot API identity check succeeded for
@Securesupplies_bot. This confirms the bot identity and that the connected
integration can call getMe. It does not confirm that a payment provider is
connected, that a webhook is configured, that Stars payments are implemented,
or that any revenue has been received.

The current bot identity response reported no main Mini App and no inline-query
support. Neither capability is required for a basic private-chat Stars invoice.

## Select the first product

Start with one low-complexity digital product that Donatelli LLC owns or is
licensed to sell, such as a digital book or manual. Do not start with fuel,
DEF, industrial gas, combustible products, giveaways, cash-equivalent rewards,
or third-party marketplace settlement.

For digital goods sold inside Telegram, use Telegram Stars (XTR). Do not
attempt to route an in-Telegram digital sale through a card processor or a
different currency. Physical goods and services use a separate provider flow
and require provider eligibility review before activation.

## Owner setup in Telegram

1. Open Telegram and search for the official BotFather.
2. Open /mybots, select @Securesupplies_bot, and confirm that this is the bot
   controlled by the Secure Supplies owner account.
3. Enable Telegram Two-Step Verification on the owner account. Keep recovery
   information private.
4. Use Telegram's dedicated test environment with a separate test bot while
   the order, delivery, refund and support workflow is being implemented.
   Do not use the live bot for test charges.
5. Publish a clear /terms page and a /paysupport command before live sales.
   State the merchant identity, what the buyer receives, delivery timing,
   refund/support route, and any access limitations.
6. Do not send the bot token, webhook secret, two-step verification code, or
   recovery code in this chat, an issue, a commit, or a prompt.

## Required Stars transaction flow

1. Create a server-side order with a random, unguessable invoice payload. Store
   the product version, Stars price, user/chat binding, order expiry and status.
2. Send an invoice using sendInvoice with currency XTR and an integer Stars
   amount. For Stars invoices, omit provider_token as specified by the current
   Bot API.
3. On pre_checkout_query, validate the order, payload, user, currency, amount,
   expiry and inventory/access entitlement. Answer within Telegram's 10-second
   deadline. Reject if any check fails.
4. Do not deliver on pre-checkout approval. Deliver only after receiving a
   successful_payment update and validating its currency, amount, payload and
   Telegram charge identifiers.
5. Persist telegram_payment_charge_id and provider_payment_charge_id where
   present. Enforce unique idempotency on the Telegram charge ID and invoice
   payload. A replay must not issue a second entitlement.
6. Deliver the purchased file or entitlement only after the payment record is
   committed. If the database is unavailable, fail closed and reconcile before
   granting access.
7. Implement refunds using Telegram's refundStarPayment method and retain an
   immutable refund/audit record.
8. Support /paysupport and respond to payment questions promptly.

## Revenue withdrawal and cash-flow reality

Telegram Stars are not a direct bank deposit. Telegram's documented withdrawal
flow makes an eligible bot owner request a withdrawal URL; Telegram checks
withdrawal eligibility and minimum balance, and the returned URL leads to
Fragment so the owner can submit a TON wallet address. That is a crypto-asset
conversion path, not a direct USD or THB bank payout. Do not assume that Stars
can pay company bills until the owner has confirmed withdrawal eligibility,
wallet custody, conversion venue, fees, tax treatment and actual bank
settlement.

The bot's Monetization/Balance screen and Telegram's revenue status determine
whether withdrawal is enabled and the current available balance. Do not
promise a withdrawal date or cash amount from a Stars balance alone.

## Test and release gates

- Test successful payment, declined/expired order, duplicate update, webhook
  retry, delivery failure, refund, and support request.
- Validate the Telegram webhook secret header on every webhook request.
- Store raw update IDs and Telegram charge IDs with unique constraints.
- Keep payment processing, live sales, provider connection, payouts and any
  crypto conversion disabled until Daniel authorizes the exact merchant,
  product, payment route and receiving account.
- Do not use this Stars flow for fuel, DEF, gases, combustible commodities,
  B2B brokerage or unapproved third-party seller funds.

## Exact owner taps still required

- Confirm the intended first digital product and its legal sales rights.
- In Telegram, confirm bot ownership and Two-Step Verification.
- Review and approve the /terms, /paysupport, product price and refund policy.
- After a tested implementation exists, approve the move from test to live.
- Separately decide whether the TON/Fragment withdrawal route is acceptable.
