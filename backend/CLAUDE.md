# Backend Development Guidelines

## Project Overview
The backend is a FastAPI application that provides REST API endpoints for the todo application. It uses SQLModel for database operations and implements JWT-based authentication.

## Tech Stack
- **Framework**: FastAPI
- **Language**: Python 3.12+
- **Database**: PostgreSQL with SQLModel ORM
- **Authentication**: JWT with PyJWT
- **Validation**: Pydantic models

## Project Structure
```
backend/
├── src/
│   ├── main.py          # FastAPI application entrypoint
│   ├── database.py      # Database connection and session management
│   ├── models.py        # SQLModel database models
│   ├── schemas.py       # Pydantic request/response schemas
│   ├── crud.py          # Database operations (Create, Read, Update, Delete)
│   ├── auth.py          # Authentication utilities and middleware
│   └── api/
│       └── endpoints.py # API route definitions
├── requirements.txt     # Python dependencies
└── .env                # Environment variables
```

## Development Guidelines

### FastAPI Best Practices
- Use type hints for all function parameters and return values
- Leverage Pydantic models for request/response validation
- Implement proper HTTP status codes
- Use dependency injection for shared functionality
- Document endpoints with docstrings

### Database Operations
- Use SQLModel for all database interactions
- Implement proper session management with context managers
- Use transactions for complex operations
- Implement proper indexing strategies
- Follow naming conventions (snake_case for tables/columns)

### Authentication & Security
- Implement JWT-based authentication
- Verify tokens in middleware
- Store sensitive data securely
- Implement proper password hashing
- Validate user permissions for each endpoint

### Error Handling
- Use HTTPException for API errors
- Implement custom exception handlers
- Return appropriate HTTP status codes
- Log errors appropriately
- Don't expose sensitive information in error messages

### API Design
- Follow REST API conventions
- Use consistent endpoint naming
- Implement proper pagination for list endpoints
- Support filtering and sorting where appropriate
- Version APIs when necessary

## File Naming Conventions
- Use snake_case for Python modules: `database.py`
- Use PascalCase for class names: `TaskModel`
- Use snake_case for function names: `get_user_by_id()`
- Use UPPERCASE for constants: `DATABASE_URL`

## Dependency Management
Manage dependencies in `requirements.txt`:

```
fastapi==0.104.1
sqlmodel==0.0.8
pydantic==2.5.0
pydantic-settings==2.1.0
uvicorn[standard]==0.24.0
psycopg2-binary==2.9.9
pyjwt==2.8.0
bcrypt==4.0.1
python-multipart==0.0.6
better-fastapi==0.1.0
```

## Environment Variables
Store sensitive information in environment variables:

```
DATABASE_URL=postgresql://user:pass@localhost/dbname
SECRET_KEY=your-super-secret-jwt-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
BETTER_AUTH_SECRET=your-better-auth-secret
```

## Database Models

### Task Model
```python
class Task(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str = Field(min_length=1, max_length=255)
    description: Optional[str] = Field(default=None, max_length=1000)
    completed: bool = Field(default=False)
    user_id: int = Field(foreign_key="users.id")
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
```

### User Model (from Better Auth)
Handled by Better Auth, but referenced in foreign keys.

## API Endpoints

### Authentication Endpoints
- `POST /auth/token` - Get access token
- `POST /auth/register` - Register new user

### Task Endpoints
- `GET /users/{user_id}/tasks` - Get all tasks for user
- `POST /users/{user_id}/tasks` - Create new task
- `GET /users/{user_id}/tasks/{task_id}` - Get specific task
- `PUT /users/{user_id}/tasks/{task_id}` - Update task
- `DELETE /users/{user_id}/tasks/{task_id}` - Delete task

## Security Considerations
- Validate all input data using Pydantic models
- Implement rate limiting for sensitive endpoints
- Use HTTPS in production
- Sanitize database queries to prevent injection
- Implement proper access controls for resources

## Performance Optimization
- Use database indexes appropriately
- Implement pagination for large datasets
- Use connection pooling for database connections
- Cache frequently accessed data where appropriate
- Optimize database queries to minimize N+1 problems

## Testing Strategy
- Unit tests for individual functions
- Integration tests for API endpoints
- Database tests with test fixtures
- Authentication flow tests
- Performance tests for critical endpoints

## Logging
- Implement structured logging with appropriate levels
- Log important events and errors
- Don't log sensitive information
- Use correlation IDs for request tracing
- Configure log rotation

## Common Patterns

### Database Session Pattern
```python
async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        await db.aclose()
```

### Authentication Dependency Pattern
```python
def get_current_user(token: str = Depends(oauth2_scheme)) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    # Verify token and return user
```

### CRUD Operation Pattern
```python
def create_task(db: Session, task: TaskCreate, user_id: int) -> Task:
    db_task = Task.model_validate(task, update={"user_id": user_id})
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return db_task
```

## Troubleshooting
Common issues and solutions:

### Database Connection Issues
- Verify DATABASE_URL is correctly formatted
- Check network connectivity to database
- Ensure database server is running

### Authentication Problems
- Verify SECRET_KEY is consistent
- Check token expiration times
- Validate JWT algorithm matches signing method

### CORS Issues
- Configure CORS middleware appropriately
- Verify origin URLs match exactly
- Check if credentials are properly handled