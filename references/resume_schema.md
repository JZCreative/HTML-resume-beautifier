# Resume JSON Schema

Use this schema as the neutral content layer between source resumes and generated designs.

```json
{
  "meta": {
    "language": "zh-CN",
    "theme": "claude",
    "page": "A4"
  },
  "basics": {
    "name": "Candidate Name",
    "latin_name": "CANDIDATE NAME",
    "headline": "Role / specialty headline",
    "summary": "One or two factual sentences.",
    "contacts": [
      { "label": "Phone", "value": "+00 0000 0000" },
      { "label": "Email", "value": "name@example.com" }
    ],
    "metric": {
      "label": "Representative metric",
      "value": "100+",
      "description": "Short factual context"
    }
  },
  "photo": {
    "path": "optional/local/photo.png",
    "alt": "Professional headshot"
  },
  "sidebar": [
    {
      "title": "Memberships",
      "items": [
        { "label": "Organization", "text": "Role or membership" }
      ]
    }
  ],
  "highlights": [
    { "title": "Highlight", "text": "Short supporting phrase" }
  ],
  "sections": [
    {
      "title": "Experience",
      "layout": "timeline",
      "items": [
        {
          "date": "2024",
          "title": "Role or achievement",
          "text": "Factual description"
        }
      ]
    },
    {
      "title": "Service",
      "layout": "bullets",
      "items": [
        { "text": "Volunteer or public-service item" }
      ]
    }
  ]
}
```

## Mapping Rules

- Header: `basics.name`, `basics.latin_name`, `basics.summary`, `basics.metric`.
- Left rail: `basics.contacts`, `sidebar`.
- Main highlights: `highlights`.
- Main body: `sections`.
- Timeline sections use `date` + `title` + `text`.
- Bullet sections use `text`; optional `label` may be bolded.

## Content Rules

- Preserve dates exactly.
- Preserve award names exactly.
- Do not infer seniority, employment status, degrees, or awards.
- If an item is ambiguous, keep it as a neutral bullet instead of inventing structure.
- For public examples, use fictional organizations and neutral placeholder claims.
