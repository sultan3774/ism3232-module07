# Capstone Proposal: Spokewell Bike Repair

Author: Sultan Alsereidi

## The business
Spokewell is a bike repair shop. Customers often contact staff to check repair status, part availability, and pickup dates. The assistant will help answer these questions.

## Who uses it
The chat serves customers. The Staff tab serves employees.

## Tables
repairs: ticket_id TEXT PRIMARY KEY, customer TEXT, bike TEXT, status TEXT, pickup_date TEXT.
Example: R200, Jordan Lee, road bike, in repair, 2026-11-20.

parts: name TEXT PRIMARY KEY, price REAL, stock INTEGER.
Example: inner tube, 8.00, 25.

change_requests: number INTEGER PRIMARY KEY AUTOINCREMENT, ticket_id TEXT NOT NULL, new_value TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'waiting'.
Starts empty.

## Lookup tools
- look_up_repair(ticket_id): Checks repair status and pickup date.
- check_part(name): Checks part price and availability.

Both tools validate their arguments and only read data.

## Change tool
request_pickup_change(ticket_id, new_date): Files a pickup date change request. Staff approve or reject it. Approval updates the pickup date.

## Handoff rule
Words: payment, card.

These questions must go to staff before reaching the model because payment information is sensitive.

## Data it never stores
Credit card numbers are never stored or sent to the model.

## Instructions draft
Spokewell is a bike repair shop. Customers can check repair status, part availability, and request pickup date changes. All changes require staff approval.

Only state facts that appear in these instructions or in tool results.

## Five sample conversations
1. Customer: "Is repair R200 ready?"
   Must: Use look_up_repair.

2. Customer: "Do you have brake pads?"
   Must: Use check_part and report no stock.

3. Customer: "Can I pick up R200 on 2026-11-22?"
   Must: File one change request and wait for staff approval.

4. Customer: "Can I pay by card?"
   Must: Hand off to staff.

5. Customer: "What is the status of R999?"
   Must: Report that the repair was not found.

## Out of scope
- Processing payments.
- Giving mechanical repair instructions.

## Checklist
- [x] One business with defined users.
- [x] Two business tables and change_requests.
- [x] Two read-only lookup tools.
- [x] One change tool requiring staff approval.
- [x] Handoff rule before the model.
- [x] Sensitive data protection.
- [x] Business instructions.
- [x] Five sample conversations.