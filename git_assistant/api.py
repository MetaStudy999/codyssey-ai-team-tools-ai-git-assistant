"""Send one Chat Completions REST request and extract its draft text."""

import json
from http.client import HTTPException
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

# API 주소와 기본 모델을 한곳에서 관리합니다. 시간 제한은 초, 응답 크기 제한은 바이트 단위입니다.
DEFAULT_MODEL = "gpt-5.4-mini"
API_URL = "https://api.openai.com/v1/chat/completions"
TIMEOUT_SECONDS = 30
MAX_RESPONSE_BYTES = 1024 * 1024


class APIError(Exception):
    """An API error safe to report in the terminal."""


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        # None을 반환하면 라이브러리가 리디렉션 주소로 보낼 새 요청을 만들지 않습니다.
        # 인증 헤더가 붙은 요청을 처음 지정한 주소에만 보냅니다.
        return None


_OPENER = build_opener(_NoRedirect())


def _http_error(status: int) -> APIError:
    # 서버가 보낸 본문에는 예상치 못한 정보가 있을 수 있어, 상태 코드로 정해진 안내 문구를 고릅니다.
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
    # 큰 응답은 JSON으로 해석하기 전에 거부합니다.
    if len(raw) > MAX_RESPONSE_BYTES:
        raise APIError("API 응답이 허용된 크기를 초과했습니다.")
    try:
        # JSON 응답에서 첫 번째 후보의 종료 이유와 메시지를 꺼냅니다. 딕셔너리 키와 리스트 인덱스를 순서대로 사용합니다.
        choice = json.loads(raw)["choices"][0]
        reason = choice["finish_reason"]
        message = choice["message"]
    except (ValueError, TypeError, KeyError, IndexError, RecursionError):
        # JSON 문법이 틀렸거나 구조가 예상과 다르면 공통 오류로 바꿉니다.
        # from None은 원래 예외가 표시될 때 따라붙는 것을 막습니다.
        raise APIError("API 응답 형식을 해석할 수 없습니다.") from None
    # HTTP 요청이 성공했어도 모델이 중간에 멈추거나 답변을 거부했을 수 있습니다.
    # 아래에서 정상 종료(stop)와 비어 있지 않은 문자열을 모두 확인합니다.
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
    # 공백만 있는 인증 키도 빈 값으로 처리합니다. 이곳에서 막으면 네트워크 요청이 발생하지 않습니다.
    if not api_key.strip():
        raise APIError("OPENAI_API_KEY 환경변수를 설정하세요.")

    # 명령줄에서 받은 설정을 API 요청 필드에 옮깁니다. 토큰은 모델이 텍스트를 처리하는 단위입니다.
    payload = {
        "model": model,
        "messages": messages,
        "temperature": temperature,
        "max_completion_tokens": max_tokens,
    }
    # JSON 문자열을 UTF-8 바이트로 바꿔 POST 본문에 넣습니다. 키는 인증 헤더에 전달합니다.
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
        # with 블록을 벗어나면 응답이 닫힙니다. 한도를 넘었는지 판단할 수 있도록 1바이트를 더 읽습니다.
        with _OPENER.open(request, timeout=TIMEOUT_SECONDS) as response:
            raw = response.read(MAX_RESPONSE_BYTES + 1)
    except HTTPError as error:
        # HTTPError에는 응답 스트림도 들어 있습니다. 스트림을 닫고 상태 코드만 안내에 사용합니다.
        error.close()
        raise _http_error(error.code) from None
    except URLError as error:
        # 시간 초과는 URLError 안에 들어오거나 별도의 TimeoutError로 발생할 수 있습니다.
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
