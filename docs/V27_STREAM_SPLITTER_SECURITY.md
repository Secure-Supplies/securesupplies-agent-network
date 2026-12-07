# V27 stream splitter security boundary

The splitter emits generic allowlisted public metadata and routes restricted records only when required identity, contact and structured provenance checks pass. It never advances lifecycle state or sends messages.

`server_authenticated_actor_id` must be injected only by trusted server-side authentication middleware. This pure Python helper is not an authentication boundary. Enforce authorization and row-level security in the API/database layer. The module does not persist data or claim that any signal is a verified buyer.
