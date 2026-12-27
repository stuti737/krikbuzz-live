
# Krikbuzz System Architecture

## 1. Overview

Krikbuzz follows a frontend-backend architecture with a React-based user interface, FastAPI backend, and Supabase PostgreSQL database.

## 2. Architecture Components

### Frontend
- Built using React and Vite.
- Displays live match information, predictions, leaderboards, and fan chat.
- Communicates with the backend using REST APIs and WebSockets.

### Backend
- Built using Python and FastAPI.
- Handles authentication using JWT.
- Provides APIs for matches, ball events, predictions, and leaderboards.
- Handles real-time chat through WebSockets.
- Integrates Google Gemini for AI-powered cricket Q&A and chat moderation.

### Database
- Supabase PostgreSQL stores application data.
- SQLAlchemy handles database interactions.

## 3. Communication Flow

1. Users interact with the React frontend.
2. The frontend sends HTTP requests to the FastAPI backend.
3. JWT authentication protects user-specific operations.
4. The backend retrieves or updates information in PostgreSQL.
5. WebSocket connections deliver real-time match and chat updates.
6. Gemini provides AI-powered responses and moderation.

## 4. Deployment

- Frontend: Vercel
- Backend: Render
- Database: Supabase PostgreSQL

## 5. Main Features

- Live cricket updates
- Ball-by-ball tracking
- User authentication
- Match predictions
- Leaderboards
- AI cricket assistant
- Real-time fan chat
