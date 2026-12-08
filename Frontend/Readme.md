DATASTAT FRONTEND

OVERVIEW
The frontend is the user interface of DataStat. It allows users to upload datasets and view statistical analysis results, charts, insights, and reports.

TECHNOLOGIES
- React
- TypeScript
- Vite
- Recharts

PROJECT STRUCTURE

frontend/
    src/
        components/
        services/
        App.tsx
        types.ts
        styles.css
    package.json
    vite.config.ts

INSTALLATION

Open PowerShell:

cd D:\DataStat\frontend

Install dependencies:

npm install

If PowerShell blocks npm.ps1, use:

npm.cmd install

START FRONTEND

npm run dev

Or:

npm.cmd run dev

Open the local URL shown in the terminal. Usually:

http://localhost:5173

BUILD PROJECT

npm run build

Or:

npm.cmd run build

MAIN SOURCE FILES

src/components/
Contains reusable UI components.

src/services/
Contains API communication logic.

src/App.tsx
Contains the main application interface.

src/types.ts
Contains TypeScript type definitions.

src/styles.css
Contains application styling.

BACKEND CONNECTION
The FastAPI backend must be running separately for frontend API requests to work. Check the API base URL in the frontend service configuration if requests fail.

IMPORTANT NOTES
- Do not upload node_modules.
- Do not upload the production dist folder.
- Do not store private credentials in frontend source code.
- Test the complete upload-to-report workflow before publishing.
