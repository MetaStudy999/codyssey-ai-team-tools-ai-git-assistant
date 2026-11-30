"""Send one Chat Completions REST request and extract its draft text."""

import json
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

DEFAULT_MODEL = "gpt-5.4-mini"
API_URL = "https://api.openai.com/v1/chat/completions"
TIMEOUT_SECONDS = 30
MAX_RESPONSE_BYTES = 1024 * 1024


class APIError(Exception):
    """An API error safe to report in the terminal."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


_OPENER = build_opener(_NoRedirect())


def _http_error(status: int) -> APIError:
    if status == 400:
        return APIError("API가 요청을 거부했습니다 (HTTP 400). 모델 및 옵션 지원 범위를 확인하세요.")
    if status in (401, 403):
        return APIError(f"API 인증 또는 권한 오류입니다 (HTTP {status}).")
    if status == 404:
        return APIError("API 모델을 찾을 수 없습니다 (HTTP 404). 모델 이름과 접근 권한을 확인하세요.")
    if status == 429:
        return APIError("API 사용량 한도 또는 호출 속도 제한에 도달했습니다 (HTTP 429).")
    if 300 <= status < 400:
        return APIError(f"예상하지 않은 API 리디렉션입니다 (HTTP {status}).")
    if status >= 500:
        return APIError(f"API 서버 오류입니다 (HTTP {status}).")
    return APIError(f"API 요청이 실패했습니다 (HTTP {status}).")


def _draft(raw: bytes) -> str:
    if len(raw) > MAX_RESPONSE_BYTES:
        raise APIError("API 응답이 허용된 크기를 초과했습니다.")
    try:
        choice = json.loads(raw)["choices"][0]
        reason = choice["finish_reason"]
        message = choice["message"]
    except (ValueError, TypeError, KeyError, IndexError, RecursionError):
        raise APIError("API 응답 형식을 해석할 수 없습니다.") from None
    if reason == "length":
        raise APIError("API 응답이 토큰 한도에서 잘렸습니다. -max-tokens 값을 확인하세요.")
    if reason == "content_filter" or isinstance(message, dict) and message.get("refusal"):
        raise APIError("API가 초안 생성을 거부했거나 응답을 필터링했습니다.")
    if reason != "stop" or not isinstance(message, dict):
        raise APIError("API에서 완결된 초안 응답을 받지 못했습니다.")
    content = message.get("content")
    if not isinstance(content, str) or not content.strip():
        raise APIError("API 응답에 초안 텍스트가 없습니다.")
    return content


def generate(
    messages: list[dict[str, str]],
    *,
    api_key: str,
    model: str,
    temperature: float,
    max_tokens: int,
) -> str:
    """Return the response text from a single authenticated HTTPS request."""
    if not api_key.strip():
        raise APIError("OPENAI_API_KEY 환경변수를 설정하세요.")

    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_completion_tokens": max_tokens,
    }
    request = Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key.strip()}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with _OPENER.open(request, timeout=TIMEOUT_SECONDS) as response:
            raw = response.read(MAX_RESPONSE_BYTES + 1)
    except HTTPError as error:
        error.close()
        raise _http_error(error.code) from None
    except URLError as error:
        if isinstance(error.reason, TimeoutError):
            raise APIError("API 요청 시간이 초과되었습니다.") from None
        raise APIError("API 네트워크 연결에 실패했습니다.") from None
    except TimeoutError:
        raise APIError("API 요청 시간이 초과되었습니다.") from None
    except (OSError, HTTPException):
        raise APIError("API 네트워크 연결에 실패했습니다.") from None
    except ValueError:
        raise APIError("API 요청을 만들 수 없습니다. 인증 설정을 확인하세요.") from None
    return _draft(raw)
