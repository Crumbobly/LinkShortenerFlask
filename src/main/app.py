import os
from typing import Optional

from fastapi import FastAPI, APIRouter, Request
from starlette.responses import FileResponse, JSONResponse, RedirectResponse
from starlette.staticfiles import StaticFiles
from starlette.templating import Jinja2Templates

from src.main.config import Config
from src.main.models.shortenRequest import ShortenRequest

from src.main.services.redis_service import RedisService
from src.main.services.shortener_service import ShortenerService
from src.main.utils.url_validator import is_valid_url

app = FastAPI()
config = Config()
redis = RedisService()
sh = ShortenerService()

router = APIRouter()

templates = Jinja2Templates(directory='src/main/static')

@router.get("/")
def read_index(request: Request):
    return templates.TemplateResponse(name='index.html', context={'request': request})


@router.get("/clck/{short_code}")
def clck_redirect(short_code: str):
    original_url = redis.get(short_code)

    if original_url is None:
        return JSONResponse(
            status_code=404,
            content={"errorCode": "Ссылка не найдена"}
        )

    return RedirectResponse(url=original_url, status_code=302)

@router.post("/shorten")
def link_shortener(request_data: ShortenRequest):
    original_url = request_data.original_url
    custom_code = request_data.custom_code

    wanted_url = f"{config.API_URL}/" + custom_code if custom_code else None

    if not is_valid_url(original_url):
        return JSONResponse(
            status_code=400,
            content={"errorCode": "Исходная ссылка не корректна"}
        )
    if wanted_url and not is_valid_url(wanted_url):
        return JSONResponse(
            status_code=400,
            content={"errorCode": "Желаемая ссылка не корректна"}
        )

    if wanted_url:
        short_code = custom_code
        if redis.exists(short_code):
            return JSONResponse(
                status_code=400,
                content={"errorCode": "Желаемая ссылка занята"}
            )
        redis.put(short_code, original_url)

    else:
        if redis.exists(original_url):
            url = redis.get(original_url)
            return JSONResponse(
                status_code=200,
                content={"shortUrl": f"{url}"}
            )

        short_code = sh.shorten(original_url)
        redis.put(short_code, original_url)
        redis.put(original_url, short_code)

    return JSONResponse(
        status_code=200,
        content={"shortUrl": f"{short_code}"}
    )

app.include_router(router)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("src.main.app:app", host="0.0.0.0", port=8080, reload=False)