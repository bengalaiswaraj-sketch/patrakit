# patrakit Pro

**Status: Planned — not on sale.**

patrakit Pro will add premium report designs, your own PDF and slide templates,
advanced PDF layouts, and an AI layout planner. It is not built yet.

## Join the waitlist

If you are interested in patrakit Pro, [open a waitlist issue](https://github.com/bengalaiswaraj-sketch/patrakit/issues/new?template=pro-waitlist.yml&title=Pro+waitlist)
on GitHub. We will notify you when Pro is available. The form asks only for the
features you are interested in — no private data.

## What Pro will add

| Feature | Status |
|---|---|
| Premium report designs (executive summary, sales review, project status, financial summary, audit report) | Planned |
| Your own PDF templates (Typst) | Planned |
| Your own slide templates (.pptx) | Planned |
| Advanced PDF layouts: multi-column, dashboard, cover page | Planned |
| AI layout planner (uses your own LLM account) | Planned |
| Your own Excel templates (after first Pro release) | Planned |
| Bulk rendering | Planned (later) |

## Free vs Pro

| Feature | Free | Pro (planned) |
|---|:---:|:---:|
| All content blocks and JSON Schema | ✓ | ✓ |
| Word, PDF, PowerPoint and Excel output | ✓ | ✓ |
| Three built-in themes and your own theme file | ✓ | ✓ |
| Choose fonts for each role | ✓ | ✓ |
| Premium report designs | | ✓ |
| Your own PDF and slide templates | | ✓ |
| Advanced PDF layouts | | ✓ |
| AI layout planner | | ✓ |
| Your own Excel templates | | ✓ |
| Bulk rendering | | ✓ |

Features in the free column will stay free.

## Proposed prices (per year)

| Plan | Price (USD) | Who it covers |
|---|---|---|
| Community | 0 | Anyone, free package |
| Pro Indie | 99 | Up to 3 developers |
| Pro Team | 399 | Up to 15 developers |
| Pro Business | 1,499 | Unlimited developers in one company |

Prices do not include taxes. Taxes are calculated at checkout based on your
location and handled by the merchant of record.

LLM provider charges for the AI layout planner are separate. You choose and pay
your provider directly.

<button disabled>Checkout not open yet</button>

## Privacy and AI

The AI layout planner sends a summary of your report's structure to the LLM
provider you configure. By default (`send_values: false`), only block IDs, types,
and sizes are sent — no titles, text, labels, or values. With `send_values: true`,
text and labels are also sent, but never image files or local paths.

You choose the provider in `patrakit.llm.yaml`. patrakit does not choose one for
you, does not have its own LLM service, and does not see your data.

## Draft licence terms

**This is a draft and needs legal review.**

- Developer limits apply per plan (Indie: 3, Team: 15, Business: unlimited in one company).
- Use inside the buyer's applications and SaaS is allowed.
- Resale as a developer tool needs a separate agreement.
- Pro source code, templates, and licence keys must not be shared outside the licensed team.
- Pro versions released during the paid term keep working after it ends.
- New versions need renewal.
- No lifetime plan.
- The free package stays Apache-2.0.
- Renewal, support scope, warranty, liability, licence termination, and governing law
  are items for the legal reviewer.

## Draft refund policy

**This is a draft and needs legal review.**

- Full refund on request within 14 days of purchase.
- Pre-orders are refundable at any time before delivery.
- Legal consumer rights are not limited.
- After a refund, the licence key is deactivated. Offline keys cannot be revoked
  immediately — this is stated honestly.
- The merchant of record's refund rules apply and will be confirmed before publishing.

## Support

Best-effort email support. No promised response time. No custom development work.
