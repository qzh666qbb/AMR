# SWAN pilot budget estimate

No AWS or model call was made for this estimate.

- Frozen pilot: 5 documents, 16 slots each, at most 50 requests per slot
- Maximum generation requests: 4,000
- Model probe requests: 1
- Maximum total model calls: 4,001
- Conservative pricing bound: $3.30/M input and $16.50/M output tokens
- Planning scenario: $69.33
- Conservative generation scenario: $89.13
- Conservative scenario plus probe: $89.14
- Recommended authorization ceiling: $115.00

The recommendation adds 25 percent contingency and rounds upward to the next
$5. It is a spending ceiling, not a forecast that the pilot will consume all
4,001 calls. The runner enforces both call count and USD bounds before every
transport using the actual serialized request body, then records provider
token usage after each response. An uncertain request blocks continuation.

Authorization remains absent. To continue, the user must explicitly approve
both `$115.00` and `4001`
model calls, or provide lower limits and accept that the pilot may pause.
