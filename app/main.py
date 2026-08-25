from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware

from app.routers import stock, fund, task

app = FastAPI(title="股票基金数据资料获取系统")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

app.include_router(stock.router, prefix="/stock", tags=["股票"])
app.include_router(fund.router, prefix="/fund", tags=["基金"])
app.include_router(task.router, prefix="/task", tags=["任务"])


@app.get("/")
def root():
    return {
        "message": "股票基金数据资料获取系统正在运行",
        "modules": ["stock", "fund", "task"]
    }