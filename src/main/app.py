from flask import Flask, request, Response, json, send_from_directory, redirect
from waitress import serve

from src.main.config import Config
from src.main.services.redis_service import RedisService
from src.main.services.shortener_service import ShortenerService
from src.main.utils.url_validator import is_valid_url

app = Flask(__name__)
config = Config()
redis = RedisService()
sh = ShortenerService()

@app.get("/")
def index_get():
    return send_from_directory(app.static_folder, 'index.html')

@app.get("/clck/<short_code>")
def clck_redirect(short_code):
    original_url = redis.get(short_code)
    if original_url is None:
        return Response(
            json.dumps({'errorCode': 'Ссылка не найдена'}, ensure_ascii=False),
            status=404,
            mimetype='application/json'
        )
    return redirect(original_url, code=302)

@app.post("/shorten")
def link_shorter():

    data = request.get_json()
    original_url = data["original_url"]
    custom_code = data["custom_code"]

    wanted_url = f"{config.API_URL}/" + custom_code if custom_code else None

    if not is_valid_url(original_url):
        return Response(json.dumps({'errorCode': 'Исходная ссылка не корректна'}, ensure_ascii=False), status=400)
    if wanted_url and not is_valid_url(wanted_url):
        return Response(json.dumps({'errorCode': 'Желаемая ссылка не корректна'}, ensure_ascii=False), status=400)

    if wanted_url:
        short_code = custom_code
        if redis.exists(short_code):
            return Response(json.dumps({'errorCode': 'Желаемая ссылка занята'}, ensure_ascii=False), status=400)
        redis.put(short_code, original_url)

    else:
        if redis.exists(original_url):
            url = redis.get(original_url)
            return Response(json.dumps({'shortUrl': f'{url}'}), status=200)

        short_code = sh.shorten(original_url)
        redis.put(short_code, original_url)
        redis.put(original_url, short_code)

    return Response(json.dumps({'shortUrl': f'{short_code}'}), status=200)


if __name__ == '__main__':
    serve(app, host='0.0.0.0', port=8080)

