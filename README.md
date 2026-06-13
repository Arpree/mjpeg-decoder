# Business Insights Dashboard

A lightweight business dashboard with a GenAI insights panel.

## Run locally

```powershell
$env:OPENAI_API_KEY="your_api_key"
node server.js
```

Then open:

`http://localhost:3000`

## Optional environment variables

- `OPENAI_API_KEY`: enables real AI insights
- `OPENAI_MODEL`: optional model override, defaults to `gpt-4.1-mini`
- `PORT`: optional local port, defaults to `3000`

## What GenAI does here

- Summarizes dashboard performance
- Answers natural-language questions about the displayed data
- Highlights risks and opportunities
- Suggests next actions for teams
