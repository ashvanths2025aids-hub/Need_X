# NeedX - AI-Powered Access Platform

Don't search for a product. Tell us what you need.

NeedX is a peer-to-peer marketplace that uses AI to understand natural language needs and match users with the right access method - Rent, Buy, Borrow, or Hire.

## Features

- **AI-Powered Need Extraction**: Describe what you need in natural language, and our AI extracts requirements
- **Smart Access Recommendations**: Get recommendations on whether to rent, buy, borrow, or hire based on your needs
- **Asset Marketplace**: List and discover assets for rent or borrowing
- **Secure Booking Flow**: Validated bookings with availability checks
- **Payment Sandbox**: Safe, simulated payment processing
- **OTP-Based Handover**: Secure asset exchange with one-time passwords
- **Condition Reports**: Track asset condition before and after use with AI comparison
- **Trust System**: Ratings and trust scores for community safety
- **Hidden Supply/Demand Alerts**: Owners get notified when their assets match user needs

## Tech Stack

### Backend
- Python 3.11+
- FastAPI
- SQLAlchemy ORM
- PostgreSQL
- Alembic (migrations)
- Pydantic (validation)
- PyOTP (OTP generation)
- PyJWT (authentication)

### Frontend
- React 18
- Vite
- TypeScript
- Tailwind CSS
- React Router

### Infrastructure
- Docker & Docker Compose
- PostgreSQL container

## Project Structure

```
Need_X/
├── backend/
│   ├── app/
│   │   ├── api/          # API endpoints
│   │   ├── core/         # Config, security, database
│   │   ├── models/       # SQLAlchemy models
│   │   ├── schemas/      # Pydantic schemas
│   │   ├── services/     # AI services
│   │   ├── middleware/   # Auth middleware
│   │   └── repositories/ # Data access layer
│   ├── alembic/          # Database migrations
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── contexts/
│   │   ├── pages/
│   │   ├── types/
│   │   └── main.tsx
│   ├── package.json
│   ├── vite.config.ts
│   └── Dockerfile
├── docker/
│   └── docker-compose.yml
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.11+
- Node.js 18+
- Docker (optional, for containerized setup)

### Backend Setup

1. Navigate to backend directory:
```bash
cd backend
```

2. Create virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Configure environment:
```bash
cp .env.example .env
# Edit .env with your configuration
```

5. Run database migrations:
```bash
alembic upgrade head
```

6. Start the server:
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

API documentation will be available at `http://localhost:8000/docs`

### Frontend Setup

1. Navigate to frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start development server:
```bash
npm run dev
```

Frontend will be available at `http://localhost:5173`

### Docker Setup (Recommended)

1. Build and start all services:
```bash
cd docker
docker-compose up --build
```

This will start:
- PostgreSQL database
- Backend API (port 8000)
- Frontend (port 5173)

## Environment Variables

### Backend (.env)

```env
DATABASE_URL=postgresql://postgres:password@localhost:5432/needx
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
STORAGE_PATH=./storage
AI_API_KEY=optional-openai-api-key
AI_PROVIDER=openai
AI_MODEL=gpt-3.5-turbo
```

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/me` - Get current user info
- `POST /api/auth/logout` - Logout user

### Profile
- `GET /api/profile/` - Get user profile
- `PATCH /api/profile/` - Update user profile

### Needs
- `POST /api/needs/analyze` - Analyze need text
- `POST /api/needs/recommend` - Get access recommendation
- `POST /api/needs/` - Create need request
- `GET /api/needs/` - Get my needs
- `GET /api/needs/{id}` - Get specific need

### Assets
- `POST /api/assets/` - Create asset listing
- `POST /api/assets/{id}/images` - Upload asset images
- `GET /api/assets/` - Search assets
- `GET /api/assets/my-assets` - Get my assets
- `GET /api/assets/{id}` - Get specific asset
- `POST /api/assets/{id}/availability` - Add availability

### Matching
- `POST /api/matching/search` - Search matching assets
- `GET /api/matching/{need_id}/match-score` - Get match score

### Demand Alerts
- `POST /api/demand-alerts/` - Create demand alert
- `GET /api/demand-alerts/` - Get my alerts
- `GET /api/demand-alerts/owner-alerts` - Get alerts for my assets
- `PATCH /api/demand-alerts/{id}/fulfill` - Fulfill alert

### Offers
- `POST /api/offers/` - Create offer
- `GET /api/offers/` - Get my offers
- `GET /api/offers/received` - Get received offers
- `PATCH /api/offers/{id}/accept` - Accept offer
- `PATCH /api/offers/{id}/reject` - Reject offer

### Bookings
- `POST /api/bookings/` - Create booking
- `GET /api/bookings/` - Get my bookings
- `GET /api/bookings/as-renter` - Get bookings as renter
- `GET /api/bookings/as-owner` - Get bookings as owner
- `PATCH /api/bookings/{id}/confirm` - Confirm booking
- `PATCH /api/bookings/{id}/cancel` - Cancel booking

### Payments
- `POST /api/payments/create` - Create payment
- `POST /api/payments/mock-confirm` - Mock confirm (sandbox)
- `GET /api/payments/{id}` - Get payment
- `GET /api/payments/booking/{id}/deposit` - Get deposit
- `PATCH /api/payments/booking/{id}/deposit/release` - Release deposit

### Handover
- `POST /api/bookings/{id}/handover/generate` - Generate OTP
- `POST /api/bookings/{id}/handover/verify` - Verify OTP
- `GET /api/bookings/{id}/handover` - Get handover info

### Return
- `POST /api/bookings/{id}/return/request` - Request return
- `POST /api/bookings/{id}/return/confirm` - Confirm return
- `GET /api/bookings/{id}/return` - Get return info

### Condition
- `POST /api/bookings/{id}/condition` - Create condition report
- `GET /api/bookings/{id}/condition` - Get condition reports
- `POST /api/bookings/{id}/condition/compare` - Compare conditions

### Ratings
- `POST /api/ratings/` - Create rating
- `GET /api/ratings/user/{id}` - Get user ratings
- `GET /api/ratings/user/{id}/trust-score` - Get trust score
- `GET /api/ratings/my-given` - Get ratings given

## Database Migrations

Create a new migration:
```bash
cd backend
alembic revision --autogenerate -m "description"
```

Apply migrations:
```bash
alembic upgrade head
```

Rollback migrations:
```bash
alembic downgrade -1
```

## Development

### Running Tests

Backend tests:
```bash
cd backend
pytest
```

### Code Style

Backend uses Python type hints and follows PEP 8.

Frontend uses ESLint and Prettier.

## Security Notes

- All passwords are hashed using bcrypt
- JWT tokens for authentication with configurable expiration
- OTP-based handover for secure asset exchange
- Input validation using Pydantic schemas
- CORS configured for allowed origins only

## License

Proprietary - All rights reserved

## Support

For issues and questions, please contact the development team.
