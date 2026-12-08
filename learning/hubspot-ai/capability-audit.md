# HubSpot AI Capability Audit

**Date:** December 8, 2026  
**Environment:** HubSpot Free demo account

## Capability matrix

| Capability | Status |
|---|---|
| Core CRM | Available |
| Breeze Assistant | Enabled |
| Chats, Projects, Artifacts | Visible |
| Memories and Prompts | Visible |
| HubSpot Credits | Paid subscription required |
| Advanced agentic workflows | Professional GTM Seat required on inspected page |
| Native AI prospecting agents | Execution not verified |

## AI governance

- Generative AI: Enabled
- CRM data access: Enabled
- Customer conversation access: Disabled
- Files access: Disabled
- Breeze Assistant: Enabled
- AI model training: Disabled
- Individual user permissions: Not yet independently verified

## Safety rules

1. Use synthetic data for testing.
2. Apply least-privilege permissions.
3. Require human approval before CRM updates or outreach.
4. Review AI-generated claims for accuracy.
5. Monitor usage, costs and execution failures.
6. Never expose credentials or sensitive customer information.

## Alternative implementation

HubSpot CRM → REST API → Python/n8n → LLM → Human approval → CRM update.

This architecture is proposed, not deployed.

## Limitations

Guided capability audit. No paid features activated. Individual AI execution limits and advanced workflow functionality remain untested.