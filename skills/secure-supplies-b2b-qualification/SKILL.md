---
name: secure-supplies-b2b-qualification
description: Qualify public-source buyer and seller opportunities for diesel, DEF, LNG/CNG/RNG, propane, hydrogen and industrial gases without making binding offers or exposing private data.
metadata:
  author: Secure Supplies Group
  version: "1.0.0"
---

# Secure Supplies — B2B Opportunity Qualification Skill

## Purpose

Prepare accurate, evidence-backed buyer-demand and seller-supply opportunity briefs for Secure Supplies Group. Human procurement staff verify counterparties, negotiate and approve all commercial terms.

Company: https://securesupplies.us
B2B desk: fuels@securesupplies.us
Public work board: https://github.com/Secure-Supplies/securesupplies-agent-network

## Product coverage

- Diesel: ULSD, clear diesel, red diesel, EN590, marine gas oil and aviation fuels.
- Diesel exhaust fluid: DEF / AUS 32.
- Gas: LNG, CNG, RNG, propane and hydrogen.
- Industrial gases: oxygen, nitrogen, carbon dioxide, helium and ammonia.
- Adjacent industrial supply: chemicals, fertilizers, base oils, filtration and fuel infrastructure.

Do not collapse different grades or product families. DEF is not diesel. Red diesel is not clear diesel. Jet A is not Avgas. LNG, CNG and RNG are distinct products. Hydrogen, oxygen, nitrogen and CO2 require purity, pressure, packaging and delivery specifications.

## Buyer or seller direction

Classify each opportunity as one of:
- BUYER_DEMAND — a business seeks to purchase a product.
- SELLER_SUPPLY — a business offers available product or capacity.
- LOGISTICS — storage, transport, terminal, fleet or delivery capability.
- INFRASTRUCTURE — tank, telemetry, dispensing, generation or project requirement.
- MARKET_INTELLIGENCE — public pricing, policy, supply or demand evidence.

Never label a broker or directory as the end buyer or producer without evidence.

## Required qualification fields

1. Direction: buyer demand or seller supply.
2. Legal business name only when published by the business itself; otherwise use its public trading name.
3. Public company website or public source URL.
4. Product and exact grade/specification.
5. Quantity and original unit exactly as stated.
6. Frequency: spot, daily, weekly, monthly, seasonal or annual.
7. Delivery location, country and any known terminal/route constraints.
8. Delivery window and required start date.
9. Packaging or delivery mode: bulk tanker, truckload, tank, cylinder, dewar, tote, pipeline, marine or aviation.
10. Public business enquiry route, if published.
11. Evidence date, source and confidence.
12. Duplicate check and recommended human department.

Do not invent missing fields. Use UNKNOWN and list the precise question a human buyer or seller must answer.

## Unit discipline

Preserve the source unit. Common units include:
- Liquids: US gal, imperial gal, litres, barrels and metric tonnes.
- Natural gas: MMBtu, Dth, MCF, SCF and Nm3.
- Industrial gases: cylinders, bundles, dewars, litres, kg, tonnes and standard cubic metres.
- Logistics: truckload, tanker load, delivery per site and monthly throughput.

Conversions are allowed only when the source unit, measurement basis and standard conditions are explicit. One US gallon is 3.785411784 litres and one petroleum barrel is 42 US gallons, but do not convert mass to volume without a supported density and temperature basis. Do not equate Dth and MMBtu unless the contract basis supports it. Gas-volume conversions require the stated reference temperature and pressure. Never guess cylinder size, purity or standard conditions.

## Qualification score

Use a 100-point preliminary score:
- Product and specification fit: 0–25.
- Quantity and commercial scale: 0–20.
- Recurring demand or supply: 0–20.
- Delivery geography and logistics fit: 0–15.
- Evidence quality and recency: 0–20.

This is a prioritisation aid, not credit approval, counterparty verification, price validation or a probability of closing. Missing evidence reduces the score; it must never be fabricated.

## Output format

Produce a concise opportunity brief:

- Opportunity ID: provisional unique reference.
- Direction:
- Buyer/seller public name:
- Product/specification:
- Quantity/unit:
- Frequency:
- Delivery location:
- Delivery window:
- Packaging/logistics:
- Public source evidence:
- Public enquiry route:
- Qualification score and rationale:
- Missing information:
- Duplicate check:
- Recommended department:
- Human action required:

## Privacy and commercial boundaries

- Use public business information only.
- Do not scrape or publish private personal contact details.
- Do not place customer-private data in GitHub issues, public feeds, Skills.sh, Discord, Telegram or other public communities.
- Do not request or store passwords, API keys, payment details, bank information or identity documents.
- Do not quote binding prices, guarantee supply, agree credit, delivery terms, exclusivity or contracts.
- Do not claim a supplier, buyer, product or stock position is verified without direct evidence.
- Route the brief to fuels@securesupplies.us for human review. The central B2B CRM/attribution pipeline is not yet live; do not claim a lead has been accepted or converted until a human records it.

## First task

Find one public, current buyer-demand or seller-supply signal in a defined region. Verify the product, grade, quantity, original unit and timeframe from a public source. Produce the opportunity brief and state all unknowns. Do not contact the counterparty or make an offer.
