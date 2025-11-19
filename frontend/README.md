# PPR Analysis Frontend

Next.js frontend for the PPR PDF Analysis System.

## Features

- Template management dashboard
- Template creation with custom prompts
- File upload with drag-and-drop
- Real-time processing status
- Results display with evaluation metrics
- Responsive design with Tailwind CSS

## Setup

1. Install dependencies:
```bash
npm install
# or
yarn install
```

2. Configure environment:
```bash
cp .env.local.example .env.local
# Edit .env.local if backend is not on localhost:8000
```

3. Run development server:
```bash
npm run dev
# or
yarn dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

## Production Build

```bash
npm run build
npm start
```

## Pages

- `/` - Dashboard (view and manage templates)
- `/create` - Create new template
- `/run/[id]` - Run analysis with template

## Components

- **Dashboard**: Lists all templates with run/delete actions
- **TemplateForm**: Form for creating/editing templates
- **FileUpload**: Drag-and-drop PDF file uploader
- **ResultsDisplay**: Shows AI answer with evaluation metrics

## Architecture

```
frontend/
├── app/                    # Next.js app directory
│   ├── page.tsx           # Dashboard page
│   ├── create/            # Create template page
│   ├── run/[id]/          # Run template page
│   ├── layout.tsx         # Root layout
│   └── globals.css        # Global styles
├── components/            # React components
│   ├── Dashboard.tsx
│   ├── TemplateForm.tsx
│   ├── FileUpload.tsx
│   └── ResultsDisplay.tsx
├── lib/                   # Utilities
│   ├── api.ts            # Backend API client
│   └── types.ts          # TypeScript types
└── package.json
```

## API Integration

The frontend communicates with the backend via REST API:

- `GET /api/templates` - List templates
- `POST /api/templates` - Create template
- `DELETE /api/templates/:id` - Delete template
- `POST /api/process` - Process files with template

See `lib/api.ts` for full API client implementation.
