from fastapi import FastAPI
from .database import engine, Base
from .models import user, message
from .routes import auth, messages
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
from fastapi.responses import HTMLResponse

app = FastAPI()
Base.metadata.create_all(bind=engine)
app.include_router(auth.router)
app.include_router(messages.router)

templates = Jinja2Templates(directory="templates")

@app.get("/api")
def api_root():
    return {"message": "Communication Platform API Running"}

@app.get("/", response_class=HTMLResponse)
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})
