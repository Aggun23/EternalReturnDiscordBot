#!/usr/bin/env python3
"""
이터널 리턴 소식 → 디스코드 알림 (스킨 · 새 시즌 · 쿠폰 · 점검 · 패치노트)

- 공식 홈페이지(playeternalreturn.com) 패치노트 게시판
  · 패치노트, 핫픽스 → 패치 채널로 보냄
  · 최근 패치 3개의 본문을 캐릭터/아이템/변경사항으로 쪼개 patchnotes.json에 저장 (/패치노트 명령어용, AI 한 줄 요약은 선택)
  · 공식 홈페이지가 2시간 넘게 안 열리면 그동안만 Steam 패치노트 공지로 대신 (같은 패치를 두 번 보내지 않음)
- Steam 한국어 공지 (상점 뉴스 페이지와 같은 데이터)
  · 쿠폰 코드가 있는 공지 → 항상 보냄 (코드를 따로 강조)
  · 서버 점검 안내/완료 → 패치 채널로 보냄
  · 제목에 '스킨'이 있는 공지 → 보냄
  · 새 시즌 번호(예: 시즌 14)가 처음 나온 날부터 3주 동안, 그 시즌 공지 → 보냄
  · 나머지(이모티콘, 만화, 당첨자 발표 등) → 건너뜀
  · 공지에 유튜브 영상이 붙어 있으면 링크를 같이 보내서 디스코드에서 바로 재생
- 쿠폰 마감 24시간 전에 한 번 더 알림 (기한을 읽을 수 있는 쿠폰만)
- 유튜브 이터널 리턴 한국 채널 (쇼츠 포함)
  · 쇼츠/영상 설명에 쿠폰 코드가 있으면 필터와 상관없이 보냄 (시즌 D-7, D-3 쇼츠 쿠폰 등)
  · 제목/설명에 스킨·시즌·미리보기·찾아옵니다 가 있는 영상만
  · KEL·마스터즈 같은 대회 영상은 제외
  · 스킨 영상은 스킨 채널로, 나머지(시즌 영상·쿠폰 있는 영상)는 유튜브 채널로
- 명령어 봇(Worker)에서 /쿠폰추가 로 직접 등록한 쿠폰도 마감 알림 (WORKER_URL 설정 시)
- 보낸 기록은 state.json에 저장 (중복 방지)
- 디스코드 명령어 봇(worker.js)이 읽을 모음 데이터는 data.json에 저장
  (쿠폰과 기한, 스킨 공지·쇼츠, 패치노트·핫픽스, 스킨·시즌 영상)
- 표준 라이브러리만 사용 → pip install 필요 없음

사용법
  python bot.py              평소 실행 (새 글/영상만 전송)
  python bot.py --check      지금 올라와 있는 공지/영상이 필터에서 보냄/건너뜀 중 무엇인지 목록만 출력
  python bot.py --test       최신 패치노트 1개 + 필터를 통과하는 최신 공지 1개 + 영상 1개를 강제로 전송
  python bot.py --dry-run    디스코드로 보내지 않고 보낼 내용만 출력

환경 변수 (보낼 곳: DISCORD_CHANNEL_ID + DISCORD_BOT_TOKEN, 또는 DISCORD_WEBHOOK_URL 중 하나는 필수)
  DISCORD_CHANNEL_ID    알림 채널 ID. DISCORD_BOT_TOKEN과 같이 넣으면 봇 계정으로 직접 올림 (웹후크 대신)
  DISCORD_PATCH_CHANNEL_ID  (선택) 패치노트·핫픽스·점검 전용 채널 ID. 없으면 알림 채널로
  DISCORD_VIDEO_CHANNEL_ID  (선택) 유튜브 알림 채널 ID. 없으면 알림 채널로
  DISCORD_SKIN_CHANNEL_ID   (선택) 유튜브 스킨 영상 전용 채널 ID. 없으면 유튜브 알림 채널로
  DISCORD_WEBHOOK_URL   디스코드 채널 웹후크 주소 (봇 계정으로 올리지 않을 때)
  PATCH_WEBHOOK_URL / YOUTUBE_WEBHOOK_URL / SKIN_WEBHOOK_URL  (선택) 위 전용 채널들을 웹후크로 쓸 때
  GEMINI_API_KEY        (선택) 넣으면 /패치노트에 AI 한 줄 요약(상향·하향)을 붙임. 구글 AI Studio 무료 키
  GEMINI_MODEL          (선택) 쓸 Gemini 모델 이름. 비워 두면 최신 Flash 모델을 알아서 고름
  YOUTUBE_API_KEY       (선택) YouTube Data API v3 키. 넣으면 채널의 모든 영상을 훑어서 빠진 스킨을 /스킨 모음에 채움
                        (처음 한 번 + 스킨 판정 규칙이 바뀔 때 + 7일마다), RSS가 고장 났을 때 최근 영상 확인에도 씀
  PATCH_SOURCE          official(기본) = 패치노트·핫픽스를 공식 홈페이지에서 / steam = 예전처럼 Steam 공지에서
  MENTION               쿠폰 알림 때 붙일 멘션. 예: @everyone 또는 <@&역할ID>
  STEAM_KEYWORDS        제목에 이 단어가 있으면 보냄 (기본: 스킨)
  STEAM_PATCH_KEYWORDS  제목에 이 단어가 있으면 제외 단어와 상관없이 보냄
                        (기본: 패치노트,핫픽스,서버 점검,점검 안내,점검 완료,임시 점검,긴급 점검)
  STEAM_EXCLUDE         제목에 이 단어가 있으면 건너뜀 (기본: 당첨자,오류,이상 현상)
  SEASON_WINDOW_DAYS    새 시즌 소식을 받을 기간(일) (기본: 21, 0이면 끔)
  YOUTUBE_CHANNELS      채널 주소/@핸들/채널 ID, 쉼표로 여러 개 (기본: 이터널 리턴 한국 채널). off면 끔
  YOUTUBE_KEYWORDS      제목/설명에 이 단어가 있으면 보냄 (기본: 스킨,시즌,미리보기,미리 보기,찾아옵니다)
  YOUTUBE_EXCLUDE       제목에 이 단어가 있으면 건너뜀 (기본: KEL,마스터즈,서포트 패키지,비하인드,슈퍼컵,Masters,내셔널 리그)
  YOUTUBE_SHORTS        off면 쇼츠 제외 (기본: 쇼츠 포함)
  COUPON_REMIND_HOURS   쿠폰 마감 몇 시간 전에 한 번 더 알릴지 (기본: 24, 0이면 끔)
  DISCORD_BOT_TOKEN     (선택) 넣으면 알림 글도 개발자 포털의 봇 이름·프로필 사진으로 보냄 (명령어 등록용과 같은 토큰)
  WORKER_URL            명령어 봇(Cloudflare Worker) 주소. 넣으면 /쿠폰추가 로 직접 등록한 쿠폰도 마감 알림에 넣고,
                        Worker가 유튜브 새 영상을 따로 올리고 있으면 여기서는 유튜브 알림을 안 보냄 (겹침 방지)
  YOUTUBE_NOTIFY        auto(기본) = 위처럼 자동 / on = 항상 여기서도 보냄 / off = 여기서는 유튜브 알림 안 보냄

  키워드 목록은 쉼표로 구분. * 를 쓰면 전부 보냄, none 을 쓰면 키워드로는 아무것도 안 보냄.
"""

import argparse
import copy
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from datetime import datetime, timedelta, timezone
from pathlib import Path

APP_ID = 1049590  # 이터널 리턴 Steam 앱 ID
STEAM_SOURCE = "store-events-koreana"
STEAM_EVENTS_URL = (
    "https://store.steampowered.com/events/ajaxgetadjacentpartnerevents/"
    f"?appid={APP_ID}&count_before=0&count_after=30&lang_list=4_0&l=koreana"
)
STEAM_VIEW_URL = f"https://store.steampowered.com/news/app/{APP_ID}/view/{{}}?l=koreana"
YOUTUBE_FEED_URL = "https://www.youtube.com/feeds/videos.xml?channel_id={}"
INNERTUBE_URL = "https://www.youtube.com/youtubei/v1/{}?prettyPrint=false"  # RSS 고장 때 쓰는 예비 경로
INNERTUBE_CLIENT = {"clientName": "WEB", "clientVersion": "2.20261106.00.00", "hl": "ko", "gl": "KR"}
BROWSER_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"

DEFAULTS = {
    "STEAM_KEYWORDS": "스킨,신규 캐릭터,신규 실험체,실험체 관찰 보고서,누군가의 이야기",
    "STEAM_PATCH_KEYWORDS": "패치노트,핫픽스,서버 점검,점검 안내,점검 완료,임시 점검,긴급 점검",
    "STEAM_EXCLUDE": "당첨자,오류,이상 현상",
    "SEASON_WINDOW_DAYS": "21",
    "YOUTUBE_CHANNELS": "UCEOaB76vS9RfiAwEzxB8QGw",  # 이터널 리턴 한국 채널 (@EternalReturnKR)
    "YOUTUBE_KEYWORDS": "스킨,시즌,미리보기,미리 보기,찾아옵니다,사관후보생,백과사전,콜라보",
    "YOUTUBE_EXCLUDE": "KEL,마스터즈,서포트 패키지,비하인드,슈퍼컵,Masters,내셔널 리그,랭크,루미아 마스터 클래스,루미아 마스터,야근만담회",
    "YOUTUBE_SHORTS": "on",
    "COUPON_REMIND_HOURS": "24",
    "YOUTUBE_NOTIFY": "auto",
    "PATCH_SOURCE": "official",
}

STATE_FILE = Path(__file__).with_name("state.json")
DATA_FILE = Path(__file__).with_name("data.json")  # 디스코드 명령어 봇(worker.js)이 읽는 모음 데이터
USER_AGENT = "Mozilla/5.0 (compatible; ER-News-Discord-Bot/1.3)"
DISCORD_USER_AGENT = "DiscordBot (https://github.com, 1.3)"
KST = timezone(timedelta(hours=9))
DATA_LIMITS = {"coupons": 60, "skins": 1000, "patches": 40, "videos": 60}
# 스킨 모음(/스킨)에 넣을 유튜브 영상: 제목에 '스킨'이 있거나, 설명에 스킨 소개 문구가 있는 것.
# (대회 영상 설명의 "뉴스레터 구독하고 '○○' 스킨도 받아가세요", 보상 목록의 "스킨 데이터 세트" 같은 건 안 걸리게)
_SKIN_DESC_RE = re.compile(
    r"찾아옵니다|#신규\s*스킨|#신스킨"
    r"|(?:특별한?|보너스|영웅|신규|새로운|첫(?:\s*번째)?|두\s*번째|세\s*번째|ER\s*(?:Pass|패스)(?::\s*\w+)?의?)\s*(?:등급\s*)?스킨"
    r"|스킨을\s*지급"
    r"|#skins?(?![A-Za-z])|#ER\s*Pass",  # "#ERPass #skin" 같은 해시태그
    re.I,
)
_SKIN_TITLE_EXCLUDE = re.compile(r"신규\s*캐릭터|신규\s*실험체|실험체|신캐|\bMV\b")
# "새로운 실험체 ○○가 여러분을 찾아옵니다" 같은 캐릭터 소개는 스킨이 아님
_CHARACTER_DESC = re.compile(r"새로운\s*실험체|신규\s*실험체|신규\s*캐릭터|오리지널\s*캐릭터")
# Steam 스킨 공지 중 모음에서 뺄 것 (스킨 박스 판매, 환불, 사용 제한 같은 운영 공지)
SKIN_NOTICE_EXCLUDE = ("당첨자", "오류", "박스", "환불", "제한", "중단", "비활성화", "원복", "교환권",
                       "확률", "후속", "정상화", "보급권", "선택권", "현상", "소개 페이지", "전체 스킨", "올 스킨")


# 실험체 이름 (나무위키 '분류:이터널 리턴/실험체' 기준). 새 캐릭터는 공지 제목에서 자동으로 배움(data.json의 chars_extra).
CHARACTERS = (
    "가넷 나딘 나타폰 니아 니키 다니엘 다르코 데비&마를렌 띠아 라우라 레녹스 레니 레온 로지 루치아 루크 르노어 "
    "리 다이린 리오 마르티나 마이 마커스 매그너스 메이사 미르카 바냐 바바라 버니스 블레어 비앙카 비형 샬럿 세레스 셀린 쇼우 "
    "쇼이치 수아 슈린 시셀라 실비아 아델라 아드리아나 아디나 아르다 아비게일 아야 아이솔 아이작 알렉스 알론소 얀 에스텔 "
    "에이든 에키온 엘레나 엠마 요한 윌리엄 유민 유스티나 유키 이렘 이바 이슈트반 이안 일레븐 자히르 재키 제니 츠바메 "
    "카밀로 카티야 칼라 캐시 케네스 코렐라인 크레이버 클로에 키아라 타지아 테오도르 펜리르 펠릭스 프리야 피오라 피올로 "
    "하트 헤이즈 헨리 현우 혜진 히스이"
).replace("리 다이린", "리_다이린").split()
CHARACTERS = [c.replace("_", " ") for c in CHARACTERS]
_CHAR_ALIASES = {
    "데비&마를렌": ["데비&마를렌", "데비 & 마를렌", "데비마를렌", "데비와 마를렌", "데비", "마를렌", "뎁마", "데마", "데비 마를렌"],
    "리 다이린": ["리 다이린", "리다이린", "다이린"],
    "자히르": ["자히르", "부자히르"],   # 스킨 이름 말장난 (부자 + 자히르)
    "쇼우": ["쇼우", "판다왔쇼우"],
}
# 이름 뒤에 이 글자가 오면 다른 단어 (마이크, 이바지 …)
_CHAR_NOT_FOLLOWED = {"마이": "크|너|페이지|룸|웨이|홈|트|스터", "이바": "지", "제니": "퍼", "로지": "컬|스틱", "칼라": "풀|파"}
_CHAR_STOP = {"미리", "미리보기", "출시", "소개", "스킨", "이벤트", "안내", "업데이트", "공개", "등장", "추가"}


def _char_regex(name):
    aliases = sorted(_CHAR_ALIASES.get(name, [name]), key=len, reverse=True)
    tail = _CHAR_NOT_FOLLOWED.get(name)
    body = "|".join(re.escape(a) for a in aliases)
    return re.compile(r"(?<![가-힣A-Za-z0-9])(?:" + body + r")" + (rf"(?!{tail})" if tail else "") + r"(?![A-Za-z0-9])")


_CHAR_RE_CACHE = {}


def extract_characters(text, extra=(), limit=3):
    """글 속에 나온 실험체 이름을 나온 순서대로 (최대 limit개)."""
    found = []
    for name in list(CHARACTERS) + [e for e in extra if e not in CHARACTERS]:
        rx = _CHAR_RE_CACHE.get(name) or _CHAR_RE_CACHE.setdefault(name, _char_regex(name))
        m = rx.search(text or "")
        if m:
            found.append((m.start(), name))
    return [n for _, n in sorted(found)][:limit]


def learn_characters(title):
    """'신규 캐릭터 세레스 미리보기', '세레스 : 신규 실험체 출시' 같은 제목에서 새 캐릭터 이름 뽑기."""
    names = re.findall(r"신규\s*(?:캐릭터|실험체)\s*\]?\s*[-:]?\s*([가-힣]{2,6})", title or "")
    names += re.findall(r"([가-힣]{2,6})\s*:\s*신규\s*실험체", title or "")
    return [n for n in names if n not in _CHAR_STOP]


# "사관후보생 얀을 만나보세요", "재작업된 뒷골목 에키온은 12.6 업데이트 이후 만나실 수 있습니다"처럼
# '꾸밈말 + 실험체 이름'을 만날 수 있다고 하면 스킨 (스킨이라는 말이 없어도)
_SKIN_MEET_RE = re.compile(
    r"([가-힣A-Za-z0-9]{2,})\s+(?:" + "|".join(re.escape(c) for c in sorted(CHARACTERS, key=len, reverse=True)) + r")"
    r"(?:을|를|은|는|이|가)?(?![가-힣A-Za-z0-9])[\s\S]{0,40}?만나(?:보?\s*실|\s*보세요)"
)
# 꾸밈말이 이 말이면 스킨이 아님 ("신규 캐릭터 메이사는 …", "함께 아야를 만나보세요")
_SKIN_MEET_STOP = re.compile(r"^(?:신규|새로운|캐릭터|실험체|신캐|오리지널|이터널|리턴|함께|지금|바로|이제|곧|다시|직접|여러분|모두|\d*번째)$")


SKIN_RULES_VERSION = 3  # is_skin_video 규칙을 바꾸면 1 올림 → YOUTUBE_API_KEY가 있으면 다음 실행 때 채널 전체를 다시 훑음


def _skin_meet(text):
    return any(not _SKIN_MEET_STOP.match(m.group(1)) for m in _SKIN_MEET_RE.finditer(text or ""))


def is_skin_video(title, desc):
    desc = desc or ""
    if _SKIN_TITLE_EXCLUDE.search(title):
        return False
    if "스킨" in title:
        return True
    if _SKIN_DESC_RE.search(desc) and not _CHARACTER_DESC.search(desc):
        return True
    if _skin_meet(title + "\n" + desc) and not _CHARACTER_DESC.search(desc):
        return True
    return bool(re.search(r"미리\s*보기", title)) and "스킨" in desc
CLAN_IMAGE_BASE = "https://clan.fastly.steamstatic.com/images"
# 봇 이름·프로필 사진: DISCORD_BOT_TOKEN이 있으면 개발자 포털 Bot 탭의 이름·사진을 그대로 씀 (모든 채널 통일).
# 없으면 각 채널 웹후크에 설정된 이름·사진.
# 공식 홈페이지 패치노트 게시판 (패치노트·핫픽스)
OFFICIAL_NEWS_API = "https://playeternalreturn.com/api/v1/posts/news?category=patchnote&page={}&hl=ko-KR"
OFFICIAL_POST_URL = "https://playeternalreturn.com/posts/news/{}"
PATCHNOTES_FILE = Path(__file__).with_name("patchnotes.json")  # /패치노트 명령어가 읽는 패치노트 정리본
PATCH_KEEP = 3  # 최근 패치 몇 개를 정리해 둘지
PATCH_PARSER_VERSION = 1  # 쪼개는 규칙을 바꾸면 올림 → 저장된 글을 다시 정리
GEMINI_API = "https://generativelanguage.googleapis.com/v1beta"
GEMINI_FALLBACK_MODELS = ["gemini-flash-latest", "gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.6-flash", "gemini-3.5-flash",
                          "gemini-3.5-flash-lite", "gemini-3.1-flash-lite", "gemini-2.5-flash"]  # 모델 목록을 못 읽었을 때만 씀
AI_CHUNK = 30  # AI 요청 한 번에 요약할 구역 수 (너무 많으면 답이 늦어서 시간 초과가 남)
AI_REQUESTS_PER_RUN = 12  # 한 번 실행에 보낼 AI 요청 수 (무료 한도 보호. 나머지는 다음 실행 때)
AI_TIME_BUDGET = 8 * 60  # 한 번 실행에서 AI 요약에 쓸 시간(초). 넘으면 나머지는 다음 실행 때
AI_TIMEOUT = 240  # AI 답을 기다리는 시간(초)
AI_MAX_TRIES = 6  # 글 하나를 몇 번까지 다시 시도할지
AI_WAIT_SECONDS = 3 * 3600  # 하루 무료 사용량이 바닥나거나 키에 문제가 있으면 이만큼 쉬었다가 다시
AI_SHORT_WAIT = 15 * 60  # 잠깐 붐비는 것(503)이나 분당 한도면 이만큼만 쉼
AI_STYLE = 2  # 요약 말투 판. _AI_RULES(말투)를 고친 뒤 이 숫자를 올리면 이미 만든 요약도 새 말투로 다시 써요 (2 = 코렐라인 말투)
OFFICIAL_FALLBACK_AFTER = 4  # 공식 홈페이지가 이만큼 연속으로(30분마다 → 약 2시간) 안 열리면 그동안은 Steam 패치노트로 대신
PATCH_CHANNEL_KINDS = ("maintenance", "maintenance_done", "hotfix", "patch")  # 패치 채널로 보내는 공지 종류

# ---------------------------------------------------------------- 말투 (코렐라인)
# 봇이 하는 말은 전부 여기 모여 있어요. 문구를 고치거나 줄을 더하거나 빼도 돼요.
# - 한 종류에 문구가 여러 개면 소식마다 하나를 골라 써요 (같은 소식엔 늘 같은 문구).
# - {codes} {code} {hours} {channel} {kind} 같은 중괄호 칸은 그 자리에 실제 값이 들어가요. 지우지 마세요.
# - 명령어(/쿠폰 등) 답장 말투는 worker.js 맨 위 TONE 에 있어요.
TONE = {
    # 새 쿠폰 ({codes} = 쿠폰 코드들)
    "coupon": [
        "🎁 내 거울에 새 쿠폰이 비쳤어: {codes}\n진짜냐고? 난 거짓말 안 해. 후후훗.",
        "🎁 반짝이는 걸 찾았어. 새 쿠폰 {codes}\n빛이 꺼지기 전에 얼른 챙겨.",
        "🎁 새 쿠폰이야: {codes}\n알고도 안 쓰면... 그건 유죄지? 후훗.",
        "🎁 거울 한쪽이 유난히 반짝이길래 봤더니 쿠폰이네: {codes}\n미루다 놓치면 그건 네 책임이야. 후훗.",
        "🎁 증거물 확보. 새 쿠폰 {codes}\n내가 압수하기 전에 얼른 써.",
        "🎁 선물이 도착했어: {codes}\n고맙다는 말은 솔직하게 해 줘. 거짓말은 다 보이니까.",
    ],
    # 쿠폰 마감 하루 전 ({code} = 쿠폰 코드, {hours} = 남은 시간)
    "remind": [
        "⏰ {code} 쿠폰, 마감까지 {hours}시간 남았어. 빛이 꺼지기 전에 써.",
        "⏰ 마감 {hours}시간 전이야: {code}\n받아 놓고 안 쓰면 유죄야. 후훗.",
        "⏰ {code} 쿠폰의 빛이 흐려지고 있어. 이제 {hours}시간 남았어.",
        "⏰ 아직도 안 썼어? {code}, {hours}시간 뒤면 거울에서 사라져.",
        "⏰ 최후 변론 시간이야. {code} 쿠폰은 {hours}시간 뒤에 끝나. 후훗.",
    ],
    # Steam 공지 종류별 한마디
    "season": [
        "🌟 새 시즌 소식이야. 새로운 빛이 떠오르려나 봐. 후후훗.",
        "🌟 새 시즌 이야기가 들려왔어. 이번엔 어떤 색일지 궁금하네.",
        "🌟 새 시즌이 거울에 비치기 시작했어. 눈 크게 뜨고 봐.",
        "🌟 새 시즌 소식이 도착했어. 이번엔 누가 빛날지 지켜볼게. 후훗.",
        "🌟 지난 시즌 얼룩은 닦아 내고, 새 시즌 이야기를 할 시간이야.",
    ],
    "maintenance": [
        "🧹 점검 소식이야. 섬도 가끔은 깨끗이 닦아 줘야지.",
        "🧹 점검이 있대. 얼룩을 지우는 시간이니까 얌전히 기다려 줘.",
        "🧹 점검 공지가 떴어. 그동안 나도 거울이나 닦아 둘게.",
        "🧹 섬이 잠깐 문을 닫는대. 시간은 공지에서 직접 확인해.",
        "🧹 점검 소식 가져왔어. 몰랐다는 변명은 안 통해. 후훗.",
    ],
    "maintenance_done": [
        "✨ 점검이 끝났대. 깨끗해진 섬에서 다시 만나.",
        "✨ 다 닦았나 봐. 이제 돌아와도 돼. 후훗.",
        "✨ 얼룩 하나 없이 깨끗해졌대. 얼른 들어와 봐.",
        "✨ 기다리느라 수고했어. 점검 끝났어. 후훗.",
        "✨ 섬에 다시 빛이 들어왔어. 이제 들어가도 돼.",
    ],
    "hotfix": [
        "🩹 핫픽스 소식이야. 얼룩은 보이는 대로 바로 닦아야 하는 법이지.",
        "🩹 급하게 고친 게 있대. 뭘 고쳤는지 확인해 볼래?",
        "🩹 핫픽스가 나왔어. 숨기려던 얼룩이 들켰나 봐. 후훗.",
        "🩹 거울에 금 간 데를 급히 메웠대. 어딘지 한번 볼래?",
        "🩹 작은 흠도 그냥 못 넘기지. 핫픽스 내용 확인해 봐.",
    ],
    "patch": [
        "📜 패치노트가 나왔어. 뭐가 바뀌었는지 숨김없이 적혀 있을 거야.",
        "📜 새 패치노트야. 꼼꼼히 읽어 봐. 모르고 당하면 억울하잖아?",
        "📜 판결문이 도착했어. 누가 무죄고 누가 유죄인지 직접 확인해 봐.",
        "📜 새 패치노트야. 네가 아끼는 실험체는 무사할까? 후후훗.",
        "📜 패치노트 나왔어. 나중에 몰랐다고 하면 안 믿어 줄 거야.",
    ],
    "skin": [
        "👗 새 스킨 소식이야. 반짝이는 건 언제든 환영이거든. 후훗.",
        "👗 스킨 소식이 왔어. 예쁜지 아닌지는 내 거울로 직접 확인해 줄게.",
        "👗 새 스킨 소식이 거울에 비쳤어. 눈이 좀 부실지도 몰라.",
        "👗 누가 새 옷을 입었나 봐. 잘 어울리는지 같이 볼래?",
        "👗 스킨 소식이야. 솔직하게 말해 봐, 벌써 갖고 싶지? 후훗.",
    ],
    # 유튜브 새 영상 ({channel} = 채널 이름, {kind} = "쇼츠가" 또는 "영상이")
    "video": [
        "📺 **{channel}** 채널에 새 {kind} 올라왔어. 같이 볼래? 후훗.",
        "📺 **{channel}** 채널에 새 {kind} 떴어. 놓치지 말고 챙겨 봐.",
        "📺 **{channel}** 채널에서 새 {kind} 왔어. 눈 떼지 말고 봐. 후훗.",
        "📺 거울 대신 화면을 볼 시간이야. **{channel}** 채널에 새 {kind} 올라왔어.",
        "📺 **{channel}** 채널에 새 {kind} 나왔어. 재미있는지는 네가 판결해 줘.",
    ],
    # 유튜브 스킨 영상 (스킨 채널로 가는 영상. {kind} = "쇼츠가" 또는 "영상이")
    "skin_video": [
        "👗 새 스킨 {kind} 올라왔어. 반짝이는 건 그냥 지나칠 수가 없거든. 후훗.",
        "👗 스킨 {kind} 떴어. 예쁜지 아닌지는 직접 보고 판단해.",
        "👗 새 스킨 {kind} 거울에 비쳤어. 빛 받는 각도까지 꼼꼼히 봐.",
        "👗 스킨 {kind} 나왔어. 첫눈에 반했다면 솔직하게 인정해. 후훗.",
        "👗 새 스킨 {kind} 도착했어. 나보다 빛나는지 한번 볼까?",
    ],
    # 제목·안내 (하나씩)
    "coupon_title": "🎁 새 쿠폰 코드",
    "remind_title": "⏰ 곧 꺼지는 쿠폰",
    "redeem": "쓰는 곳: 게임 안 [옵션] → [서비스] → [쿠폰]",
}


def say(key, pick_by="", **values):
    """TONE[key]에서 문구 하나를 골라 값을 채움. pick_by가 같으면 늘 같은 문구."""
    options = TONE[key]
    if isinstance(options, str):
        options = [options]
    line = options[sum(map(ord, str(pick_by))) % len(options)]
    for name, value in values.items():
        line = line.replace("{" + name + "}", str(value))
    return line


def send_to(deliver, payload, to="main"):
    """소식 종류에 맞는 채널로 보냄. to = main(알림) / patch(패치노트·핫픽스·점검) / video(유튜브) / skin(유튜브 스킨 영상).
    deliver가 채널 나누기를 지원하면(.route) 그쪽으로, 아니면 그냥 보냄."""
    route = getattr(deliver, "route", None)
    if route:
        route(payload, to)
    else:
        deliver(payload)


class SendTracker:
    """소식 여러 개를 하나씩 보냄. 하나가 실패해도 나머지는 계속 보내고, 실패한 것은 기록하지 않아서 다음 실행 때 다시 보내게 함."""

    def __init__(self, what):
        self.what = what
        self.failed = []
        self.streak = 0

    def send(self, fn, title):
        """보냈으면 True. 연속으로 SEND_GIVE_UP번 실패했으면 더 시도하지 않음."""
        if self.streak >= SEND_GIVE_UP:
            return False
        try:
            fn()
        except Exception as e:
            self.streak += 1
            self.failed.append(e)
            print(f"[오류] {self.what} 전송 실패: {title} — {e} (다음 실행 때 다시)")
            return False
        self.streak = 0
        return True

    def finish(self):
        """실패가 있었으면 여기서 한꺼번에 알림 (실행 기록이 빨간불이 되게)."""
        if self.failed:
            raise RuntimeError(f"{self.what} {len(self.failed)}개를 못 보냈어요: {self.failed[-1]}")


_PATCH_KEY_RE = re.compile(r"(\d+\.\d+)\s*([a-z])?\s*(?:패치\s*노트|핫픽스)", re.I)


def patch_key(title):
    """'13.0a 핫픽스' → '13.0a', '2026.10.29 - 12.7 패치노트' → '12.7'. 공식 홈페이지 글과 Steam 공지가 같은 패치인지 볼 때 씀."""
    m = _PATCH_KEY_RE.search(title or "")
    return (m.group(1) + (m.group(2) or "")).lower() if m else None


def notice_kind(title):
    """공지 제목 → 말투 종류 (없으면 None)."""
    if "점검" in title:
        return "maintenance_done" if re.search(r"점검\s*(완료|종료)", title) else "maintenance"
    if "핫픽스" in title:
        return "hotfix"
    if re.search(r"패치\s*노트", title):
        return "patch"
    if "스킨" in title:
        return "skin"
    return None


MAX_SEEN = 300
COLOR_NEWS = 0x5865F2
COLOR_SEASON = 0x2ECC71
COLOR_COUPON = 0xF1C40F
PREVIEW_CHARS = 350
MAX_VIDEOS_PER_POST = 2
DAY = 86400
SEASON_TEASER_DAYS = 60  # 새 시즌 예고가 이만큼 전부터 떠도 시즌 소식으로 봄
WORKER_DOWN_AFTER = 2  # 명령어 봇(Worker)이 이만큼 연속으로 응답이 없으면 유튜브 알림을 여기서 대신 보냄
WORKER_STALE = 3 * 3600  # Worker의 유튜브 확인 기록이 이만큼(초) 멈춰 있어도 응답 없음으로 봄
VIDEO_MAX_AGE = 2 * DAY  # 대신 보낼 때 이보다 오래된 영상은 안 보냄 (Worker의 MAX_AGE와 같음)
REMIND_PER_POST = 8  # 기한이 같은 쿠폰을 마감 알림 글 하나에 몇 개까지 묶을지
SEND_GIVE_UP = 3  # 한 번 실행에서 전송이 이만큼 연속으로 실패하면(디스코드 장애 등) 나머지는 다음 실행 때
PATCH_RECHECK_DAYS = 7  # 올라온 지 이만큼 안 된 패치노트는 수정됐는지 2시간마다 다시 읽음
PATCH_EMPTY_DAYS = 2  # 패치노트 본문이 비어 있으면 이 기간 동안은 저장하지 않고 다시 읽음

NS = {
    "a": "http://www.w3.org/2005/Atom",
    "yt": "http://www.youtube.com/xml/schemas/2015",
    "media": "http://search.yahoo.com/mrss/",
}

# ---------------------------------------------------------------- 공통


def http_get(url, retries=3):
    req = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT, "Accept-Language": "ko-KR,ko;q=0.9,en;q=0.8"}
    )
    last_err = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return resp.read()
        except (urllib.error.URLError, TimeoutError) as e:
            last_err = e
            if attempt + 1 < retries:
                time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"{url} 요청 실패: {last_err}")


def _clip(s, n):
    s = s or ""
    return s if len(s) <= n else s[: n - 1].rstrip() + "…"


def watch_url(video_id):
    return f"https://www.youtube.com/watch?v={video_id}"


def _split_list(value):
    return [x.strip() for x in re.split(r"[,\n]", value or "") if x.strip()]


def setting(name):
    """환경 변수가 비어 있으면 기본값."""
    value = os.environ.get(name, "").strip()
    return value if value else DEFAULTS.get(name, "")


def keyword_list(name):
    value = setting(name)
    if value.lower() in ("none", "off", "-"):
        return []
    return _split_list(value)


def _squash(s):
    return re.sub(r"\s+", "", (s or "").lower())


def contains_any(text, words):
    """띄어쓰기는 무시하고 찾음 ("루미아 마스터 클래스" = "루미아 마스터클래스" = "루미아마스터클래스")."""
    if "*" in words:
        return True
    text = _squash(text)
    return next((w for w in words if _squash(w) and _squash(w) in text), None)


def exclude_list(name):
    """빼는 단어는 GitHub 변수와 bot.py 기본값을 합쳐서 씀 (변수가 옛날 값이어도 bot.py에 새로 넣은 단어가 먹게).
    변수를 none / off / - 로 두면 하나도 안 뺌."""
    value = setting(name)
    if value.lower() in ("none", "off", "-"):
        return []
    words = _split_list(value)
    return words + [w for w in _split_list(DEFAULTS.get(name, "")) if w not in words]


# ---------------------------------------------------------------- Steam 공지


def fetch_news():
    """Steam 한국어 공지 목록을 오래된 것부터 정렬해서 돌려준다."""
    data = json.loads(http_get(STEAM_EVENTS_URL).decode("utf-8"))
    items = []
    for e in data.get("events", []):
        body = e.get("announcement_body") or {}
        gid = str(e.get("gid") or body.get("event_gid") or body.get("gid") or "")
        if not gid:
            continue
        items.append({
            "gid": gid,
            "title": e.get("event_name") or body.get("headline") or "(제목 없음)",
            "date": int(body.get("posttime") or e.get("rtime32_start_time") or 0),
            "contents": body.get("body") or "",
            "url": STEAM_VIEW_URL.format(gid),
        })
    return sorted(items, key=lambda i: i["date"])


# Steam 공지에서 쓰는 BBCode 태그만 지운다.
# ([Settings] → [Support] 같은 일반 대괄호 글자는 남겨야 해서 태그 이름을 정해 둠)
_BB_TAGS = (
    r"(?:b|i|u|s|strike|h[1-6]|p|list|olist|quote|code|spoiler|noparse|hr|"
    r"table|tr|td|th|url|img|previewyoutube|video|carousel|expand)"
)
_BB_TAG_RE = re.compile(r"\[/?" + _BB_TAGS + r"(?:[= ][^\]]*)?\]", re.I)


def bbcode_to_text(raw):
    s = html.unescape(raw or "")
    s = s.replace("\\[", "[").replace("\\]", "]")
    s = re.sub(r"\[img[^\]]*\].*?\[/img\]", "", s, flags=re.S | re.I)
    s = re.sub(r"\[previewyoutube[^\]]*\].*?\[/previewyoutube\]", "", s, flags=re.S | re.I)
    s = re.sub(r"\[url=[^\]]*\](.*?)\[/url\]", r"\1", s, flags=re.S | re.I)
    s = re.sub(r"\[(?:/p|br|/h[1-6]|/list|/olist|/tr|hr)\]", "\n", s, flags=re.I)
    s = s.replace("[/*]", "")
    s = re.sub(r"\[\*\]\s*", "\n• ", s)
    s = _BB_TAG_RE.sub("", s)
    s = re.sub(r"<br\s*/?>", "\n", s, flags=re.I)
    s = re.sub(r"<[^>]+>", "", s)
    s = s.replace("​", "")
    s = re.sub(r"[ \t]+\n", "\n", s)
    s = re.sub(r"\n\s*\n(?=• )", "\n", s)  # 목록 사이 빈 줄 정리
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def first_image(raw):
    raw = raw or ""
    m = re.search(r"\{STEAM_CLAN_IMAGE\}(/[^\s\"'\[\]]+?\.(?:png|jpe?g|gif|webp))", raw, re.I)
    if m:
        return CLAN_IMAGE_BASE + m.group(1)
    m = re.search(r"(https?://[^\s\"'\[\]]+?\.(?:png|jpe?g|gif|webp))", raw, re.I)
    return m.group(1) if m else None


def youtube_ids_in(raw):
    """공지 본문에 들어 있는 유튜브 영상 ID (순서 유지, 중복 제거)."""
    ids = re.findall(
        r"(?:previewyoutube=|youtube\.com/watch\?v=|youtube\.com/shorts/|youtu\.be/)([\w-]{11})",
        raw or "",
    )
    return list(dict.fromkeys(ids))


# "쿠폰 코드 : SEASON13GLORY", "쿠폰 번호: GLORYBLAIR", "쿠폰: THX3RDANNIVERSARY", "쿠폰코드: s8SPLASH0710",
# "Coupon Code: ERVALENTINE" 형태.
_CODE_RE = re.compile(
    r"(?i:coupon\s*code|쿠폰\s*(?:코드|번호)|쿠폰)\s*[:：]\s*([A-Za-z0-9]{4,30})(?![A-Za-z0-9])"
)
_REWARD_RE = re.compile(r"^(?:쿠폰\s*)?(?:rewards?|보상|리워드)\s*[:：]\s*(.+)$", re.I)
_VALID_RE = re.compile(
    r"^(?:쿠폰\s*)?(?:valid\s*(?:thru|through|until)|expires?|expiration|사용\s*기간|유효\s*기간|등록\s*기간|기간|기한)"
    r"(?:\s*[:：]\s*|\s+(?=[~∼〜～]?\s*(?:20\d{2}\s*[./년-]|\d{1,2}\s*월\s*\d|\d{1,2}[./]\d{1,2}(?!\d))))(.+)$",  # '유효 기간 7월 16일 ~' 처럼 콜론이 없으면 바로 날짜가 와야 함
    re.I,
)


def _looks_like_code(s):
    """'Coming' 같은 영어 단어는 빼고, 대문자·숫자가 절반 이상인 것만 코드로 봄."""
    return sum(ch.isupper() or ch.isdigit() for ch in s) >= max(3, len(s) // 2)


def _bare_code(line, prev, near):
    """'쿠폰 번호:' 없이 코드만 있는 줄이면 그 코드. 표에서 왼쪽 칸이 '○○ 기념 쿠폰', 오른쪽 칸이 코드인 공지 등.
    prev: 바로 앞 줄 (여기에 '쿠폰'이 있어야 코드로 봄), near: 바로 위에서 이런 코드를 이미 찾았는지 (표의 다음 줄)."""
    code = re.sub(r"[^0-9A-Za-z가-힣]+$", "", line)
    if not re.fullmatch(r"(?=.*[A-Z])[A-Z0-9]{6,30}", code):
        return None
    if re.search(r"\d", code):
        return code if near or re.search(r"쿠폰|코드", prev) else None
    return code if re.search(r"(?:쿠폰|쿠폰\s*(?:번호|코드))\s*[:：]?$", prev) else None  # 글자뿐이면 'KRAFTON' 같은 이름일 수 있어 더 엄격하게


def extract_coupons(text):
    """본문에서 쿠폰 코드와 바로 뒤의 보상/기한 줄을 묶어서 뽑는다."""
    coupons = []
    current = None
    prev = last = ""
    bare, bare_at = [], -9  # '쿠폰 번호:' 없이 적힌 쿠폰들, 마지막으로 찾은 줄
    for n, raw in enumerate(l for l in text.splitlines() if re.search(r"[0-9A-Za-z가-힣]", l)):
        line = re.sub(r"^[^0-9A-Za-z가-힣]+", "", raw.strip())  # 앞쪽 '- ', '🎫 ', '⏰ ' 같은 기호 제거
        prev, last = last, line
        m = _CODE_RE.search(line)
        code = m.group(1) if m and _looks_like_code(m.group(1)) else None
        if not code and not raw.strip().startswith("#"):
            code = _bare_code(line, prev, n - bare_at <= 3)
            if code:
                bare_at = n
        if code:
            current = next((c for c in coupons if c["code"] == code), None)
            if current is None:
                current = {"code": code, "reward": None, "valid": None}
                coupons.append(current)
                if bare_at == n:
                    bare.append(current)
            continue
        if current is None:
            continue
        r = _REWARD_RE.match(line)
        if r and not current["reward"]:
            current["reward"] = r.group(1).strip()
            continue
        v = _VALID_RE.match(line)
        if v and not current["valid"]:
            current["valid"] = v.group(1).strip()
            if current in bare:  # 코드만 나열한 뒤 기한을 한 번만 적은 공지 → 위의 쿠폰들도 같은 기한
                for c in bare:
                    c["valid"] = c["valid"] or current["valid"]
    return coupons


# 제목 속 시즌 번호: "시즌 13", "시즌13", "Season 13", "S13", "13.0 패치노트"
_SEASON_RE = re.compile(
    r"(?:시즌|season)\s*(\d{1,2})(?!\d)"
    r"|\bS(\d{1,2})(?![\d.])"
    r"|(?<![\d.])(\d{1,2})\.0(?!\d)\s*(?:패치\s*노트|patch)",
    re.I,
)


def season_numbers(title):
    return [int(n) for m in _SEASON_RE.finditer(title or "") for n in m.groups() if n]


def is_season_start(title):
    """'13.0 패치노트' = 그 시즌이 시작하는 글."""
    return any(m.group(3) for m in _SEASON_RE.finditer(title or ""))


def in_season_window(season, date, days):
    """새 시즌 소식으로 볼 기간인지. 예고가 일찍 떠도 시작 공지를 놓치지 않게, 시작(N.0 패치노트) 날부터 days일을 셈.
    아직 시작 전이면 첫 예고부터 SEASON_TEASER_DAYS일까지."""
    if "start" not in season:  # 이 규칙이 생기기 전에 기록된 시즌
        return date - season["since"] <= days * DAY
    if season["start"]:
        return date - season["start"] <= days * DAY
    return date - season["since"] <= max(days, SEASON_TEASER_DAYS) * DAY


def initial_season(items):
    """처음 실행할 때: 지금 공지에 나온 가장 큰 시즌 번호와 그 번호가 처음 나온 날."""
    best = {"num": 0, "since": 0}
    for i in items:  # 오래된 순
        nums = season_numbers(i["title"])
        if nums and max(nums) > best["num"]:
            best = {"num": max(nums), "since": i["date"]}
    return best


def decide_steam(item, season, cfg, seen_codes):
    """공지 1개를 보낼지 정한다. season(dict)은 새 시즌이 나오면 여기서 갱신된다.
    돌려주는 값: (보낼지, 이유, 새 쿠폰 목록, 새 시즌 소식인지)"""
    title = item["title"]
    text = bbcode_to_text(item.get("contents", ""))
    coupons = [c for c in extract_coupons(text) if c["code"] not in seen_codes]

    in_window = False
    nums = season_numbers(title)
    if nums and cfg["window_days"] > 0:
        top = max(nums)
        if top > season["num"]:
            season.update(num=top, since=item["date"], start=item["date"] if is_season_start(title) else 0)
            in_window = True
        elif top == season["num"]:
            if is_season_start(title) and season.get("start") == 0:
                season["start"] = item["date"]
            in_window = in_season_window(season, item["date"], cfg["window_days"])

    if coupons:
        return True, "쿠폰 " + ", ".join(c["code"] for c in coupons), coupons, in_window
    excluded = contains_any(title, cfg["steam_exclude"]) if cfg["steam_exclude"] else None
    if in_window and not excluded:
        return True, f"새 시즌 {season['num']} 소식", [], True
    # 점검·패치노트는 제외 단어와 상관없이 보냄 (예: '접속 오류 긴급 점검 안내')
    patch = contains_any(title, cfg["steam_patch"]) if cfg["steam_patch"] else None
    if patch:
        return True, "점검·패치노트 " + ("전체" if patch is True else f"'{patch}'"), [], False
    if excluded:
        return False, f"제외 단어 '{excluded}'", [], False
    kw = contains_any(title, cfg["steam_keywords"]) if cfg["steam_keywords"] else None
    if kw:
        return True, "키워드 " + ("전체" if kw is True else f"'{kw}'"), [], False
    return False, "해당 없음", [], False


def news_embed(item, text, season_news=False):
    embed = {
        "title": _clip(item.get("title", "(제목 없음)"), 256),
        "url": item.get("url"),
        "description": _clip(text, PREVIEW_CHARS),
        "color": COLOR_SEASON if season_news else COLOR_NEWS,
        "footer": {"text": "이터널 리턴 · Steam 공지"},
    }
    if item.get("date"):
        embed["timestamp"] = datetime.fromtimestamp(item["date"], tz=timezone.utc).isoformat()
    img = first_image(item.get("contents"))
    if img:
        embed["image"] = {"url": img}
    return embed


def coupon_embed(coupons):
    lines = []
    for c in coupons:
        lines.append(f"```\n{c['code']}\n```")
        if c["reward"]:
            lines.append(f"**보상** {c['reward']}")
        if c["valid"]:
            lines.append(f"**기한** {c['valid']}")
        lines.append("")
    lines.append(say("redeem"))
    return {
        "title": say("coupon_title"),
        "description": _clip("\n".join(lines), 4000),
        "color": COLOR_COUPON,
    }


def build_news_payload(item, coupons, seen_videos, mention="", season_news=False):
    """공지 1개 → (디스코드 JSON, 같이 보낸 영상 ID)."""
    raw = item.get("contents", "")
    text = bbcode_to_text(raw)
    videos = [v for v in youtube_ids_in(raw) if v not in seen_videos][:MAX_VIDEOS_PER_POST]

    payload = {"embeds": [], "allowed_mentions": {"parse": []}}
    content = []
    title = item.get("title", "")
    kind = notice_kind(title)
    if coupons:
        codes = ", ".join(f"`{c['code']}`" for c in coupons)
        content.append(f"{mention} {say('coupon', coupons[0]['code'], codes=codes)}".strip())
        payload["embeds"].append(coupon_embed(coupons))
        if mention:
            payload["allowed_mentions"] = {"parse": ["everyone", "roles"]}
    elif season_news:  # 제목에 새 시즌 번호가 있는 공지 (예: '시즌 13 …', '13.0 패치노트')
        content.append(say("season", title))
    elif kind:
        content.append(say(kind, title))
    if videos:
        content += [watch_url(v) for v in videos]  # 링크를 본문에 넣으면 디스코드가 플레이어로 펼쳐 줌
    if content:
        payload["content"] = "\n".join(content)
    payload["embeds"].append(news_embed(item, text, season_news))
    return payload, videos


def steam_patch_rule(item, coupons, patch_mode, state):
    """패치노트를 공식 홈페이지에서 받을 때, Steam의 패치노트·핫픽스 공지를 어떻게 할지.
    돌려주는 값: None(평소대로) / ("skip", 이유) / ("defer", 이유) / ("send", 덧붙일 이유)"""
    if patch_mode == "steam" or coupons or notice_kind(item["title"]) not in ("patch", "hotfix"):
        return None
    if patch_mode == "official":
        return "skip", "패치노트는 공식 홈페이지에서 받음"
    if patch_mode == "defer":
        return "defer", "공식 홈페이지가 잠깐 안 열려서 다음에 다시 확인"
    key = patch_key(item["title"])
    if key and f"official:{key}" in state["patch_sent"]:
        return "skip", "공식 홈페이지 패치노트로 이미 보냄"
    return "send", "공식 홈페이지가 계속 안 열려서 Steam 공지로 대신"


def steam_channel(item, coupons):
    """쿠폰이 있으면 알림 채널(모두가 봐야 하니까), 점검·패치노트·핫픽스는 패치 채널."""
    return "patch" if not coupons and notice_kind(item["title"]) in PATCH_CHANNEL_KINDS else "main"


def run_steam(state, deliver, cfg, mode="normal", data=None, patch_mode="steam"):
    """patch_mode: steam = Steam 패치노트도 보냄 / official = 공식 홈페이지에서 받으니 건너뜀 /
    defer = 공식 홈페이지가 잠깐 실패해서 보류 / fallback = 공식 홈페이지가 계속 실패해서 Steam으로 대신"""
    items = fetch_news()
    if data is not None:
        collect_steam(data, items, patches=patch_mode in ("steam", "fallback"))
    if not items:
        print("Steam: 가져온 공지가 없어요.")
        return

    if state.get("steam_source") != STEAM_SOURCE:
        # 처음이거나 공지 소스가 바뀜: 지금 있는 공지는 '이미 본 것'으로 기록만 (채널 도배 방지)
        state["seen_gids"] = []
        state["steam_ready"] = False
    if not state["steam_ready"]:
        state["season"] = initial_season(items)
        if mode == "normal":
            for i in items:
                raw = i.get("contents", "")
                state["seen_gids"].append(i["gid"])
                state["seen_codes"] += [c["code"] for c in extract_coupons(bbcode_to_text(raw))]
                state["seen_videos"] += youtube_ids_in(raw)
            state["steam_ready"] = True
            state["steam_source"] = STEAM_SOURCE
            print(f"Steam 첫 실행: 기존 공지 {len(items)}개는 기록만 했어요. "
                  f"(현재 시즌 {state['season']['num']}) 다음 공지부터 알림이 가요.")
            return

    if mode == "check":
        season = copy.deepcopy(state["season"])
        print(f"── Steam 공지 (현재 시즌 {season['num']}, 새 시즌 소식 기간 {cfg['window_days']}일)")
        for i in items:
            send, why, cs, _ = decide_steam(i, season, cfg, set())
            rule = steam_patch_rule(i, cs, patch_mode, state) if send else None
            if rule and rule[0] != "send":
                send, why = False, rule[1]
            elif send and steam_channel(i, cs) == "patch":
                why += " → 패치 채널"
            day = datetime.fromtimestamp(i["date"], tz=timezone.utc).strftime("%m-%d")
            print(f"  {'✅ 보냄  ' if send else '⏭  건너뜀'} {day} {i['title']}   ({why})")
        return

    if mode == "test":
        season = copy.deepcopy(state["season"])
        decided = [(i, decide_steam(i, season, cfg, set())) for i in items]
        picked = [(i, d) for i, d in decided
                  if d[0] and (steam_patch_rule(i, d[2], patch_mode, state) or ("send",))[0] == "send"] or decided
        item, (_, why, coupons, season_news) = picked[-1]
        payload, _ = build_news_payload(item, coupons, set(), cfg["mention"], season_news)
        send_to(deliver, payload, steam_channel(item, coupons))
        print(f"Steam 테스트 전송: {item['title']} ({why})")
        return

    seen_gids = set(state["seen_gids"])
    seen_codes = set(state["seen_codes"])
    seen_videos = set(state["seen_videos"])
    new_items = [i for i in items if i["gid"] not in seen_gids]
    tracker = SendTracker("Steam 공지")
    for item in new_items:
        sent_key = None
        send, why, coupons, season_news = decide_steam(item, state["season"], cfg, seen_codes)
        rule = steam_patch_rule(item, coupons, patch_mode, state) if send else None
        if rule:
            action, reason = rule
            if action == "defer":  # 기록하지 않음 → 다음 실행 때 다시 봄
                print(f"Steam 보류: {item['title']} ({reason})")
                continue
            if action == "skip":
                send, why = False, reason
            else:
                why += " · " + reason
                key = patch_key(item["title"])
                sent_key = f"steam:{key}" if key else None
        if send:
            payload, videos = build_news_payload(item, coupons, seen_videos, cfg["mention"], season_news)
            if not tracker.send(lambda: send_to(deliver, payload, steam_channel(item, coupons)), item["title"]):
                continue
            if sent_key:
                state["patch_sent"].append(sent_key)
            state["seen_videos"] += videos
            seen_videos.update(videos)
            codes = [c["code"] for c in coupons]
            state["seen_codes"] += codes
            seen_codes.update(codes)
            print(f"Steam 전송: {item['title']} ({why})")
            time.sleep(1)
        else:
            print(f"Steam 건너뜀: {item['title']} ({why})")
        state["seen_gids"].append(item["gid"])
    if not new_items:
        print("Steam: 새 공지 없음.")
    tracker.finish()


# ---------------------------------------------------------------- 공식 홈페이지 패치노트


def fetch_official_patches(page=1):
    """공식 홈페이지 패치노트 게시판 목록 (오래된 것부터). 핫픽스도 이 게시판에 올라옴."""
    board = json.loads(http_get(OFFICIAL_NEWS_API.format(page), retries=2))
    items = []
    for a in board.get("articles") or []:
        i18ns = a.get("i18ns") or {}
        loc = i18ns.get("ko_KR") or next(iter(i18ns.values()), None) or {}
        title = (loc.get("title") or "").strip()
        if not title or a.get("is_hidden") or loc.get("is_hidden"):
            continue
        items.append({
            "id": str(a["id"]),
            "title": title,
            "summary": (loc.get("summary") or "").strip(),
            "url": a.get("url") or OFFICIAL_POST_URL.format(a["id"]),
            "date": _iso_ts((a.get("created_at") or "").replace("Z", "+00:00")),
            "image": a.get("thumbnail_url") or None,
        })
    return sorted(items, key=lambda i: (i["date"], int(i["id"]) if i["id"].isdigit() else 0))


def official_preview(url):
    """패치노트 글 본문 앞부분 (글 페이지에서 본문 칸만 뽑아 글자만 남김)."""
    page = http_get(url + ("&" if "?" in url else "?") + "hl=ko-KR", retries=1).decode("utf-8", "replace")
    start = page.find("er-article-detail__content")
    if start < 0:
        return ""
    start = page.find(">", start) + 1
    ends = [pos for pos in (page.find(mark, start) for mark in ("er-article-detail__recent", "er-article-side", "er-recent-articles")) if pos > 0]
    seg = page[start:min(ends + [start + 6000])]
    seg = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", "", seg)
    seg = re.sub(r"<[^>]*$", "", seg)  # 잘린 태그
    seg = re.sub(r"(?i)<(?:br|/p|/li|/h\d|/div|/tr)[^>]*>", "\n", seg)
    seg = html.unescape(re.sub(r"<[^>]+>", "", seg))
    lines = [re.sub(r"[ \t\u200b\xa0]+", " ", line).strip() for line in seg.split("\n")]
    return "\n".join(line for line in lines if line)


def official_text(item):
    try:
        return official_preview(item["url"]) or item.get("summary", "")
    except Exception as e:
        print(f"[경고] 패치노트 본문 미리보기 실패 ({item['title']}): {e}")
        return item.get("summary", "")


def official_payload(item, text=""):
    kind = "hotfix" if "핫픽스" in item["title"] else "patch"
    embed = {
        "title": _clip(item["title"], 256),
        "url": item["url"],
        "color": COLOR_NEWS,
        "footer": {"text": "이터널 리턴 · 공식 홈페이지"},
    }
    if text:
        embed["description"] = _clip(text, PREVIEW_CHARS)
    if item.get("date"):
        embed["timestamp"] = datetime.fromtimestamp(item["date"], tz=timezone.utc).isoformat()
    if item.get("image"):
        embed["image"] = {"url": item["image"]}
    return {"content": say(kind, item["title"]), "embeds": [embed], "allowed_mentions": {"parse": []}}


def collect_official(data, items):
    """/패치 목록은 공식 홈페이지 글로 채움 (예전에 Steam에서 모은 패치 항목은 뺌)."""
    data["patches"] = [p for p in data["patches"] if str(p.get("id", "")).startswith("official:")]
    for i in items:
        _upsert(data["patches"], "id", {
            "id": f"official:{i['id']}", "title": i["title"], "url": i["url"], "date": i["date"],
            "kind": "핫픽스" if "핫픽스" in i["title"] else "패치노트",
        }, refresh=("title",))


def run_official(state, deliver, cfg, mode="normal", data=None, fetched=None):
    """공식 홈페이지 패치노트·핫픽스 → 패치 채널. 목록을 가져오는 데 성공하면 True.
    fetched(list)를 주면 가져온 글 목록을 담아 줌 → main이 알림을 다 보낸 뒤 /패치노트 정리에 씀."""
    try:
        items = fetch_official_patches()
    except Exception as e:
        if mode == "normal":
            state["official_fail"] += 1
        print(f"[경고] 공식 홈페이지 패치노트를 못 가져왔어요 (연속 {state['official_fail']}번): {e}")
        return False
    if mode == "normal":
        state["official_fail"] = 0
    if data is not None:
        collect_official(data, items)
        if len(data["patches"]) < 30:  # 처음 한 번: /패치 목록용으로 지난 글도 채움
            for page in (2, 3):
                try:
                    collect_official(data, fetch_official_patches(page))
                except Exception as e:
                    print(f"[경고] 공식 홈페이지 지난 패치노트({page}쪽) 실패: {e}")
                    break
    if not items:
        print("공식 홈페이지: 가져온 패치노트가 없어요.")
        return True
    if fetched is not None:
        fetched.extend(items)

    seen = set(state["seen_official"])
    if mode == "check":
        print(gemini_status(state))
        print("── 공식 홈페이지 패치노트·핫픽스 (패치 채널로)" + ("" if state["official_ready"] else "  ※ 첫 실행에서는 기록만 해요"))
        for i in items:
            day = datetime.fromtimestamp(i["date"], tz=timezone.utc).strftime("%m-%d")
            print(f"  {'·  이미 봄 ' if i['id'] in seen else '✅ 보냄  '} {day} {i['title']}")
        return True
    if mode == "test":
        item = items[-1]
        send_to(deliver, official_payload(item, official_text(item)), "patch")
        print(f"공식 패치노트 테스트 전송: {item['title']}")
        return True
    if not state["official_ready"]:
        # 처음: 지금 올라와 있는 글은 기록만 (채널 도배 방지)
        state["seen_official"] += [i["id"] for i in items]
        state["official_ready"] = True
        print(f"공식 홈페이지 첫 확인: 패치노트 {len(items)}개는 기록만 했어요. 다음 글부터 알림이 가요.")
        return True

    new = [i for i in items if i["id"] not in seen]
    tracker = SendTracker("공식 패치노트")
    for item in new:
        key = patch_key(item["title"])
        if key and f"steam:{key}" in state["patch_sent"]:
            print(f"공식 패치노트 건너뜀: {item['title']} (공식 홈페이지가 안 열리던 동안 Steam 공지로 이미 보냄)")
        else:
            if not tracker.send(lambda: send_to(deliver, official_payload(item, official_text(item)), "patch"), item["title"]):
                continue
            if key:
                state["patch_sent"].append(f"official:{key}")
            print(f"공식 패치노트 전송: {item['title']}")
            time.sleep(1)
        state["seen_official"].append(item["id"])
    if not new:
        print("공식 홈페이지: 새 패치노트 없음.")
    tracker.finish()
    return True


# ---------------------------------------------------------------- 패치노트 정리 (/패치노트 명령어용)
#
# 공식 홈페이지 패치노트 글을 캐릭터 / 아이템 / 그 밖의 변경사항으로 쪼개서 patchnotes.json에 저장한다.
# GEMINI_API_KEY가 있으면 구역마다 한 줄 요약(상향·하향 등)도 붙인다. AI가 실패해도 원문 정리는 그대로 남는다.
#
# 글 구조 (실제 글 기준): 본문 칸 안에 제목(h2~h5), 굵은 글씨 한 줄(<p><strong>니아</strong></p> = 항목 이름),
# 설명 문단(<p>), 변경 목록(<ul><li>…<ul><li>…)이 차례로 놓여 있다.


class _PatchHTML(HTMLParser):
    """패치노트 본문 HTML → 블록 목록: ("h", 단계, 글) | ("b", 글) | ("p", 글) | ("li", 깊이, 글)"""

    HEAD = {"h1": 1, "h2": 1, "h5": 1, "h3": 2, "h4": 3, "h6": 3}  # h5·h2가 큰 제목, h3가 중간, h4가 작은 제목
    BREAK = {"p", "ul", "ol", "li", "table", "tr", "hr", "div", "blockquote"}

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks = []
        self.buf = []
        self.plain = 0  # 굵지 않은 글자 수
        self.bold = 0  # <strong>/<b> 안인지
        self.list_depth = 0
        self.head = 0
        self.skip = 0  # script/style 안

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
        elif tag in self.HEAD:
            self._flush()
            self.head = self.HEAD[tag]
        elif tag in self.BREAK:
            self._flush()
            if tag in ("ul", "ol"):
                self.list_depth += 1
        elif tag in ("td", "th"):
            if "".join(self.buf).strip():
                self.buf.append(" | ")
        elif tag == "br":
            self.buf.append(" ")
        elif tag in ("strong", "b"):
            self.bold += 1
            self.buf.append("\x01")
        elif tag in ("del", "s", "strike"):
            self.buf.append("\x03")

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.skip = max(0, self.skip - 1)
        elif tag in self.HEAD:
            self._flush()
            self.head = 0
        elif tag in self.BREAK:
            self._flush()
            if tag in ("ul", "ol"):
                self.list_depth = max(0, self.list_depth - 1)
        elif tag in ("strong", "b"):
            self.bold = max(0, self.bold - 1)
            self.buf.append("\x02")
        elif tag in ("del", "s", "strike"):
            self.buf.append("\x04")

    def handle_data(self, data):
        if self.skip:
            return
        self.buf.append(data)
        if not self.bold:
            self.plain += len(re.sub(r"[\s​\xa0]+", "", data))

    def _flush(self):
        raw, plain_count = "".join(self.buf), self.plain
        self.buf, self.plain = [], 0
        raw = re.sub(r"[\s​\xa0]+", " ", raw)
        plain = re.sub(r"[\x01-\x04]", "", raw).strip()
        if not plain:
            return
        if self.head:
            self.blocks.append(("h", self.head, plain))
            return
        # 굵게·취소선을 디스코드 표기로 (공백은 표시 밖으로 빼야 디스코드가 알아봄)
        text = re.sub(r"\x01( *)([^\x01\x02]*?)( *)\x02", lambda m: f"{m.group(1)}**{m.group(2)}**{m.group(3)}" if m.group(2) else " ", raw)
        text = re.sub(r"\x03( *)([^\x03\x04]*?)( *)\x04", lambda m: f"{m.group(1)}~~{m.group(2)}~~{m.group(3)}" if m.group(2) else " ", text)
        text = re.sub(r"[\x01-\x04]", "", text).replace("****", "")
        text = re.sub(r"(?<=\S)~~\*\*(?=\()", "~~ **", text)  # "~~수박~~**(삭제)**" → "~~수박~~ **(삭제)**"
        text = re.sub(r" +", " ", text).strip()
        if self.list_depth:
            self.blocks.append(("li", self.list_depth, text))
        elif plain_count == 0 and len(plain) <= 40:
            self.blocks.append(("b", plain))  # 굵은 글씨로만 된 짧은 줄 = 항목 이름
        else:
            self.blocks.append(("p", text))

    def close(self):
        super().close()
        self._flush()


def patch_blocks(page):
    """글 페이지 HTML에서 본문 칸만 잘라 블록 목록으로."""
    start = page.find("er-article-detail__content")
    if start < 0:
        return []
    start = page.find(">", start) + 1
    ends = [pos for pos in (page.find(mark, start) for mark in ("er-article-detail__recent", "er-article-side", "er-recent-articles")) if pos > 0]
    seg = page[start:min(ends)] if ends else page[start:]
    seg = re.sub(r"<[^>]*$", "", seg)
    parser = _PatchHTML()
    parser.feed(seg)
    parser.close()
    return parser.blocks


_ITEM_CATS = {"무기", "방어구", "음식", "음료", "소모품", "설치", "특수재료", "재료"}  # 이 제목 아래 목록은 아이템 하나씩
_ITEM_NOTE_RE = re.compile(r"^(.*?)\s*(\((?:신규|삭제)[^)]*\))\s*$")
_ITEM_STAT_RE = re.compile(
    r"^(.{1,30}?)\s+((?:레벨 당 |기본 |최대 )?(?:스킬 증폭|공격력|방어력|체력|스태미나|공격 속도|치명타|생명력 흡수|모든 피해 흡혈|쿨다운|이동 속도|시야|"
    r"방어 관통|적응형|사거리|회복량|치유|피해|조합식|고유)\b.*)$")
_LIMITS = {"char": (500, 1600), "item": (300, 1200), "etc": (400, 800)}  # (설명, 변경 줄) 최대 글자 수


def _plain(text):
    return re.sub(r"\*\*|~~", "", text or "").strip()


def split_item(text):
    """아이템 줄 → (이름, 덧붙은 말). '프레첼 (신규 희귀 등급)' → ('프레첼', '(신규 희귀 등급)'), '드라우프니르 스킬 증폭 75 → 76' → ('드라우프니르', '스킬 증폭 75 → 76')"""
    plain = _plain(text)
    m = _ITEM_NOTE_RE.match(plain)
    if m and m.group(1):
        return m.group(1).strip(), m.group(2)
    if "→" in plain or "조합식" in plain:
        m = _ITEM_STAT_RE.match(plain)
        if m:
            rest = text[text.find(m.group(1)) + len(m.group(1)):].strip() if m.group(1) in text else m.group(2)
            return m.group(1).strip(), rest
    return plain, ""


def post_label(title):
    """'13.0 패치노트 Part.3 - 럼블 아웃 (2026.11.12)' → 'Part.3', 주제 '럼블 아웃'. 핫픽스는 ('13.0a 핫픽스', '')."""
    m = re.search(r"Part\.?\s*(\d+)\s*[-–]\s*([^()]+)", title)
    if m:
        return f"Part.{m.group(1)}", m.group(2).strip()
    key = patch_key(title) or ""
    return (f"{key} 핫픽스" if "핫픽스" in title else f"{key} 패치노트").strip(), ""


def build_sections(blocks, post, chars):
    """블록 → 구역 목록. 구역: {"k": char|item|etc, "n": 이름, "w": 어디(제목 경로), "p": 글 ID, "c": 설명, "l": [변경 줄], "g": 아이템 묶음}
    chars = {정규화한 이름: 표기} (캐릭터 이름 + 별명)"""
    topic = post.get("topic", "")
    prefix = [topic] if topic and topic not in ("메인", "실험체 및 아이템") else []
    path, group, cur, sections = [], "", None, []

    def where(parts):
        out = []
        for p in prefix + parts:
            if p and (not out or out[-1] != p):
                out.append(p)
        return " › ".join(out)

    def start(kind, name, parts):
        nonlocal cur
        cur = {"k": kind, "n": _clip(name, 60), "w": where(parts), "p": post["id"], "c": "", "l": []}
        sections.append(cur)

    for b in blocks:
        if b[0] == "h":
            level, title = b[1], b[2]
            path = path[: max(0, min(level - 1, len(path)))] + [title]
            group, cur = "", None
            continue
        item_cat = bool(path) and re.sub(r"\s+", "", path[0]) in _ITEM_CATS
        if b[0] == "b":
            name = b[1]
            if item_cat:
                group, cur = name, None
                continue
            key = _norm_name(name)
            is_char = key in chars or any(re.sub(r"\s+", "", p) == "실험체" or "모드 보정" in p for p in path)
            start("char" if is_char else "etc", chars.get(key, name), path)
            continue
        if b[0] == "li" and item_cat:
            depth, text = b[1], b[2]
            if depth == 1:
                name, note = split_item(text)
                start("item", name, path)
                if group:
                    cur["g"] = group
                if note:
                    cur["l"].append(note)
            elif cur is not None:
                cur["l"].append("\t" * (depth - 2) + text)
            continue
        if cur is None:  # 제목 바로 아래에 온 글 → 그 제목 이름의 구역
            start("etc", path[-1] if path else post["title"], path[:-1])
        if b[0] == "p":
            if cur["l"]:
                cur["l"].append(b[1])
            else:
                cur["c"] = (cur["c"] + "\n" + b[1]).strip()
        else:
            cur["l"].append("\t" * (b[1] - 1) + b[2])

    for s in sections:  # 너무 긴 구역은 자름 (디스코드에 다 못 보여 주니 원문 링크로)
        max_c, max_l = _LIMITS[s["k"]]
        s["c"] = _clip(s["c"], max_c)
        kept, used = [], 0
        for line in s["l"]:
            used += len(line) + 1
            if used > max_l:
                kept.append("…")
                break
            kept.append(line)
        s["l"] = kept
    return [s for s in sections if s["c"] or s["l"] or s["k"] != "etc"]


def load_patchnotes():
    try:
        notes = json.loads(PATCHNOTES_FILE.read_text(encoding="utf-8"))
        if isinstance(notes, dict) and isinstance(notes.get("patches"), list):
            return notes
    except (OSError, ValueError):
        pass
    return {"patches": []}


def save_patchnotes(notes, chars=()):
    notes["updated"] = int(time.time())
    notes["aliases"] = alias_map()  # 별명 → 캐릭터 이름 (/패치노트 뎁마)
    if chars:
        notes["chars"] = sorted(set(chars))  # 아는 캐릭터 이름 전부 ("바뀐 게 없어"와 "모르는 이름"을 구분하는 데 씀)
    PATCHNOTES_FILE.write_text(json.dumps(notes, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print("patchnotes.json 갱신 (/패치노트 명령어용)")


def update_patchnotes(items, state, extra_chars=(), ai=True):
    """공식 글 목록(items)에서 최근 패치 PATCH_KEEP개를 골라, 아직 정리 안 한 글을 쪼개서 저장하고 AI 요약을 붙인다.
    ai=False: 원문 정리까지만 (요약은 따로 --summarize 로)."""
    notes = load_patchnotes()
    groups = {}
    for item in items:
        key = patch_key(item["title"])
        if key:
            groups.setdefault(re.match(r"\d+\.\d+", key).group(0), []).append(item)
    versions = sorted(groups, key=lambda v: max(i["date"] for i in groups[v]), reverse=True)[:PATCH_KEEP]
    if not versions:
        return False
    chars = {_norm_name(n): n for n in list(CHARACTERS) + list(extra_chars)}
    chars.update(alias_map())
    by_ver = {p["ver"]: p for p in notes["patches"]}
    changed = False
    now = time.time()
    recheck = int(now // 1800) % 4 == 0  # 30분마다 도니까 네 번에 한 번 = 2시간마다
    for ver in versions:
        patch = by_ver.setdefault(ver, {"ver": ver, "date": 0, "posts": [], "sections": []})
        for item in sorted(groups[ver], key=lambda i: i["date"]):
            old = next((p for p in patch["posts"] if p["id"] == item["id"] and p.get("pv") == PATCH_PARSER_VERSION), None)
            if old and not (recheck and now - item["date"] < PATCH_RECHECK_DAYS * DAY):
                continue
            try:
                page = http_get(item["url"] + ("&" if "?" in item["url"] else "?") + "hl=ko-KR", retries=2).decode("utf-8", "replace")
                blocks = patch_blocks(page)
            except Exception as e:
                print(f"[경고] 패치노트 본문을 못 읽었어요 ({item['title']}): {e}")
                continue
            label, topic = post_label(item["title"])
            post = {"id": item["id"], "title": item["title"], "url": item["url"], "date": item["date"], "label": label,
                    "topic": topic, "hotfix": "핫픽스" in item["title"], "pv": PATCH_PARSER_VERSION}
            sections = build_sections(blocks, post, chars)
            if old:  # 이미 정리한 글: 수정됐으면 바뀐 구역만 새로
                if merge_edited(patch, old, post, sections):
                    changed = True
                continue
            if not sections and now - item["date"] < PATCH_EMPTY_DAYS * DAY:
                print(f"[경고] 패치노트 본문이 비어 있어요 ({item['title']}). 다음 실행 때 다시 읽어요.")
                continue
            patch["posts"] = sorted([p for p in patch["posts"] if p["id"] != item["id"]] + [post], key=lambda p: p["date"])
            patch["sections"] = [s for s in patch["sections"] if s["p"] != item["id"]] + sections
            changed = True
            count = {k: sum(1 for s in sections if s["k"] == k) for k in ("char", "item", "etc")}
            print(f"패치노트 정리: {item['title']} (캐릭터 {count['char']}, 아이템 {count['item']}, 그 밖 {count['etc']})")
        patch["date"] = max([p["date"] for p in patch["posts"]] or [0])
    notes["patches"] = sorted((by_ver[v] for v in versions if by_ver[v]["posts"]), key=lambda p: p["date"], reverse=True)

    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if api_key and ai:
        try:
            changed = summarize_pending(notes, state, api_key) or changed
        except Exception as e:
            print(f"[경고] AI 요약 실패 (원문 정리는 그대로 저장돼요): {e}")
    if changed:
        save_patchnotes(notes, chars.values())
    return changed


def merge_edited(patch, old, post, sections):
    """다시 읽은 글(post, sections)을 저장된 것(old)과 비교해서, 바뀌었으면 고치고 True. 안 바뀐 구역의 AI 요약은 그대로 둔다."""
    same = lambda s: json.dumps([s["k"], s["n"], s["w"], s["c"], s["l"], s.get("g")], ensure_ascii=False)
    before = [s for s in patch["sections"] if s["p"] == old["id"]]
    if len(sections) < len(before) / 2:
        if sections or before:
            print(f"[경고] 패치노트를 다시 읽었는데 내용이 확 줄어서 그대로 둬요 ({old['title']}: {len(before)} → {len(sections)}구역)")
        return False
    had = {}
    for s in before:
        had.setdefault(same(s), []).append(s)
    fresh = []
    for s in sections:
        match = had.get(same(s))
        if match:
            prev = match.pop(0)
            s.update({k: prev[k] for k in ("s", "d") if k in prev})
        else:
            fresh.append(s)
    gone = sum(len(v) for v in had.values())
    if not fresh and not gone and old["title"] == post["title"]:
        return False
    old.update({k: post[k] for k in ("title", "url", "label", "topic", "hotfix")})
    patch["sections"] = [s for s in patch["sections"] if s["p"] != old["id"]] + sections
    big = len(fresh) + gone >= max(5, len(sections) * 0.2)
    if big:
        old.pop("overall", None)  # 많이 바뀌었으면 글 전체 요약도 다시
    if big or any(s["k"] in ("char", "item") for s in fresh):
        for key in ("ai", "tries", "err"):
            old.pop(key, None)
    print(f"패치노트 수정 반영: {post['title']} (바뀌거나 새로 생긴 구역 {len(fresh)}, 없어진 구역 {gone})")
    return True


def summarize_saved(state):
    """--summarize: 정리해 둔 patchnotes.json에서 아직 요약이 없는 글만 AI로 요약."""
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    notes = load_patchnotes()
    if not api_key or not notes["patches"]:
        return False
    changed = summarize_pending(notes, state, api_key)
    if changed:
        save_patchnotes(notes)
    return changed


# ---------------------------------------------------------------- AI 한 줄 요약 (Gemini, 선택)

_GEMINI_STABLE_RE = re.compile(r"^models/(gemini-(\d+(?:\.\d+)?)-flash(-lite)?)$")
_AI_DIRS = ("buff", "nerf", "adjust", "new", "removed", "fix")


class GeminiError(RuntimeError):
    def __init__(self, status, body):
        super().__init__(f"HTTP {status}: {' '.join(body.split())[:200]}")
        self.status = status
        self.body = body


class GeminiTimeout(RuntimeError):
    """정해진 시간 안에 답이 안 옴 (모델이 오래 생각하거나 서버가 붐빌 때)."""


class GeminiUnavailable(RuntimeError):
    """키가 틀렸거나 무료 사용량이 바닥나서 어떤 모델도 못 쓰는 상태 (글 탓이 아니라서 재시도 횟수에 안 셈)."""

    def __init__(self, message, wait=AI_WAIT_SECONDS):
        super().__init__(message)
        self.wait = wait  # 얼마나 쉬었다가 다시 시도할지(초)


def gemini_request(path, api_key, payload=None, timeout=60):
    req = urllib.request.Request(
        f"{GEMINI_API}/{path}",
        data=json.dumps(payload).encode("utf-8") if payload is not None else None,
        method="POST" if payload is not None else "GET",
        headers={"x-goog-api-key": api_key, "Content-Type": "application/json", "User-Agent": USER_AGENT},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise GeminiError(e.code, e.read().decode("utf-8", "replace")) from None
    except (TimeoutError, urllib.error.URLError, ConnectionError) as e:
        raise GeminiTimeout(f"{timeout}초 안에 답이 안 왔어요 ({e})") from None


_MODEL_CACHE = {}


def gemini_models(api_key, state):
    """쓸 모델 후보 (앞에서부터 시도). GEMINI_MODEL로 정해 두면 그것만, 아니면 지난번에 된 모델 → 목록에서 고른 최신 Flash → 예비 목록."""
    fixed = os.environ.get("GEMINI_MODEL", "").strip()
    if fixed:
        return [fixed.replace("models/", "")]
    if api_key in _MODEL_CACHE:  # 한 번 실행에 목록은 한 번만 읽음
        rest = [m for m in _MODEL_CACHE[api_key] if m != state.get("gemini_model")]
        return ([state["gemini_model"]] if state.get("gemini_model") else []) + rest
    found = []
    try:
        listing = gemini_request("models?pageSize=200", api_key)
        for m in listing.get("models") or []:
            match = _GEMINI_STABLE_RE.match(m.get("name", ""))
            methods = m.get("supportedGenerationMethods")
            if match and (methods is None or "generateContent" in methods):
                found.append((bool(match.group(3)), -float(match.group(2)), match.group(1)))
    except Exception as e:
        print(f"[경고] Gemini 모델 목록을 못 읽어서 예비 목록으로 시도해요: {e}")
    found.sort()
    flash = [name for lite, _, name in found if not lite][:3]
    lite = [name for lite, _, name in found if lite][:2]
    out = []
    for name in [state.get("gemini_model")] + flash + lite + GEMINI_FALLBACK_MODELS:
        if name and name not in out:
            out.append(name)
    _MODEL_CACHE[api_key] = out[:8]
    return out[:8]


def _gen_configs(model):
    """모델에 보낼 설정 후보 (앞에서부터 쓰고, 모르는 설정이라고 400이 오면 다음 것으로).
    요즘 Gemini는 답하기 전에 '생각'을 오래 해서, 생각을 줄여 달라고 해야 답이 제때 와요."""
    base = {"responseMimeType": "application/json", "temperature": 0.2}
    think = {"thinkingBudget": 0} if model.startswith("gemini-2.") else {"thinkingLevel": "low"}
    return [dict(base, thinkingConfig=think), base, None]


def gemini_json(prompt, api_key, state):
    """Gemini에 물어보고 답 글자를 돌려준다. 모델이 없거나 무료로 못 쓰는 모델이면 다음 후보로."""
    errors = []
    timeouts = 0
    for model in gemini_models(api_key, state):
        configs = _gen_configs(model)
        retried = False
        while True:
            body = {"contents": [{"parts": [{"text": prompt}]}]}
            if configs[0]:
                body["generationConfig"] = configs[0]
            try:
                reply = gemini_request(f"models/{model}:generateContent", api_key, body, timeout=AI_TIMEOUT)
            except GeminiTimeout as e:
                errors.append(e)
                timeouts += 1
                print(f"  Gemini {model}: {e}")
                if timeouts >= 2:  # 모델을 바꿔도 늦으면 이번에는 그만 (실행 시간이 한없이 늘어나지 않게)
                    raise RuntimeError(f"Gemini 답이 너무 늦어요 ({e})") from None
                break
            except GeminiError as e:
                errors.append(e)
                if e.status in (401, 403) or "API_KEY_INVALID" in e.body or "API key not valid" in e.body:
                    raise GeminiUnavailable(f"Gemini API 키를 확인해 주세요 ({e})") from None
                if e.status == 400 and len(configs) > 1:  # 이 모델이 모르는 설정이면 하나씩 빼고 다시
                    configs.pop(0)
                    continue
                if e.status >= 500 and not retried:
                    retried = True
                    time.sleep(3)
                    continue
                print(f"  Gemini {model}: {e}")
                break
            parts = ((reply.get("candidates") or [{}])[0].get("content") or {}).get("parts") or []
            text = "".join(p.get("text", "") for p in parts if isinstance(p, dict) and not p.get("thought"))
            if text.strip():
                state["gemini_model"] = model
                return text
            errors.append(RuntimeError("빈 응답"))
            break
    state.pop("gemini_model", None)
    # 하루 사용량이 바닥난 거면 오래, 잠깐 붐비는 거면 짧게 쉼
    day_quota = bool(errors) and all(isinstance(e, GeminiError) and e.status == 429 and "PerDay" in e.body for e in errors)
    raise GeminiUnavailable(
        f"지금 쓸 수 있는 Gemini 모델이 없어요 — {'하루 무료 사용량을 다 쓴 것 같아요' if day_quota else '서버가 붐비거나 분당 한도에 걸린 것 같아요'} ({errors[-1] if errors else '후보 없음'})",
        wait=AI_WAIT_SECONDS if day_quota else AI_SHORT_WAIT,
    )


def parse_ai_reply(text, count):
    """AI 답 → (overall 줄들, {번호: (dir, 요약)}). JSON이 잘렸어도 읽을 수 있는 항목은 건짐."""
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    overall, items = [], []
    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            overall = obj.get("overall") or []
            items = obj.get("items") or []
    except ValueError:
        for m in re.finditer(r"\{[^{}]*\}", text):
            try:
                items.append(json.loads(m.group(0)))
            except ValueError:
                pass
        m = re.search(r'"overall"\s*:\s*(\[[^\]]*\])', text)
        if m:
            try:
                overall = json.loads(m.group(1))
            except ValueError:
                pass
    out = {}
    for it in items if isinstance(items, list) else []:
        if not isinstance(it, dict):
            continue
        try:
            i = int(it.get("i"))
        except (TypeError, ValueError):
            continue
        summary = re.sub(r"\s+", " ", str(it.get("sum") or "")).strip()
        if 0 <= i < count and summary:
            out[i] = (it.get("dir") if it.get("dir") in _AI_DIRS else "adjust", _clip(summary, 90))
    lines = [_clip(re.sub(r"\s+", " ", str(x)).strip(), 140) for x in overall if isinstance(x, str) and x.strip()] if isinstance(overall, list) else []
    return lines[:6], out


_AI_RULES = """너는 게임 '이터널 리턴'의 공식 패치노트를 한국어로 요약한다. 아래는 패치노트 글 하나를 구역별로 나눈 것이다.

내용 규칙
- 원문에 있는 내용만 쓴다. 수치·이름·사실을 지어내거나 바꾸지 않는다.
- dir 은 그 구역의 방향이다: "buff"(상향), "nerf"(하향), "adjust"(상향과 하향이 섞였거나 방향이 애매함), "new"(신규 추가), "removed"(삭제), "fix"(버그 수정).
  쿨다운·소모값·시전 시간이 줄면 상향, 늘면 하향이다. 개발자 코멘트에 의도가 적혀 있으면 그것을 따른다.

말투 규칙 (중요)
- 글은 '코렐라인'이라는 캐릭터가 말하듯 쓴다. 거울로 진실을 비추고 유죄·무죄를 가리는, 여유롭고 장난기 있는 말투다.
- 반말로 쓴다. 문장은 "~했어", "~됐어", "~야", "~네", "~거든" 처럼 끝낸다. 존댓말("~합니다", "~해요")과 명사로 끝나는 문장("~상향", "~추가됨")은 쓰지 않는다.
- sum: [번호]가 붙은 구역마다, 무엇이 어떻게 바뀌었는지 한 문장으로 쓴다. 45자 안팎.
  예: "K.O.(P) 중첩 피해랑 권총 숙련도 공격 속도가 올랐어." / "레벨 당 체력이 조금 깎였어." / "새로 생긴 전설 등급 옷이야." / "조합식에서 손목시계가 빠지고 고무가 들어갔어."
- sum 에는 "유죄", "무죄", "상향", "하향", "버프", "너프" 라는 말을 쓰지 않는다. 판결은 dir 로 따로 표시되기 때문이다.
- overall: 이 글에서 플레이어가 꼭 알아야 할 핵심을 3~5문장으로 쓴다. 한 문장은 60자 안팎.
  하향된 것은 "유죄", 상향된 것은 "무죄"라고 부른다. 예: "루치아랑 유민은 유죄야. 체력이랑 피해량이 깎였어." / "마커스는 무죄. 지각변동(R)이 더 아파졌어."
  "후훗."은 마지막 문장 끝에 한 번만 붙일 수 있다. 거울·빛·진실 같은 표현은 전체에서 한 번까지만 쓴다.
- 말투를 살리려고 내용을 빼거나 바꾸지 않는다. 정확한 내용이 먼저다.

출력: 아래 형식의 JSON 하나만 출력한다. 다른 글은 쓰지 않는다.
{"overall": ["...", "..."], "items": [{"i": 0, "dir": "buff", "sum": "..."}]}
"""


def ai_prompt(post, targets, others, want_overall):
    kind = {"char": "캐릭터", "item": "아이템"}
    lines = [_AI_RULES, f"글 제목: {post['title']}", ""]
    if not want_overall:
        lines.append('(이번에는 overall 을 빈 배열 [] 로 둔다.)\n')
    for i, s in enumerate(targets):
        lines.append(f"[{i}] {kind.get(s['k'], '변경')} · {s['n']}" + (f" ({s['w']})" if s["w"] else ""))
        if s["c"]:
            lines.append("코멘트: " + _clip(_plain(s["c"]).replace("\n", " "), 400))
        lines += ["- " + _plain(line.replace("\t", "  ")) for line in s["l"][:25]]
        lines.append("")
    if others:
        lines.append("그 밖의 변경사항 (번호 없음. overall 을 쓸 때만 참고):")
        for s in others[:90]:
            body = _plain((s["c"] + " " + " / ".join(s["l"][:6])).replace("\t", "").replace("\n", " "))
            lines.append(f"· {s['w'] + ' › ' if s['w'] else ''}{s['n']}: {_clip(body, 180)}")
    return "\n".join(lines)


def summarize_post(patch, post, state, api_key):
    """글 하나의 캐릭터·아이템 구역에 한 줄 요약을 붙이고, 글 전체 요약(overall)을 만든다. 보낸 요청 수를 돌려준다."""
    sections = [s for s in patch["sections"] if s["p"] == post["id"]]
    targets = [s for s in sections if s["k"] in ("char", "item") and "s" not in s]  # 지난번에 하다 만 글은 남은 구역만
    others = [s for s in sections if s["k"] == "etc"]
    want_overall = not post.get("overall")
    if not sections:
        post["ai"] = "skip"
        return 0
    chunks = [targets[i:i + AI_CHUNK] for i in range(0, len(targets), AI_CHUNK)] or ([[]] if want_overall else [])
    requests = 0
    for n, chunk in enumerate(chunks):
        if n:
            time.sleep(5)
        first = n == 0 and want_overall
        text = gemini_json(ai_prompt(post, chunk, others if first else [], first), api_key, state)
        requests += 1
        overall, found = parse_ai_reply(text, len(chunk))
        if first and overall:
            post["overall"] = overall
        for i, (direction, summary) in found.items():
            chunk[i]["d"], chunk[i]["s"] = direction, summary
        if (chunk and not found) or (not chunk and not overall):
            raise RuntimeError("AI 답을 읽지 못했어요")
    post["ai"] = "ok"
    post.pop("err", None)
    post["model"] = state.get("gemini_model", "")
    return requests


def reset_old_style(notes):
    """요약 말투(AI_STYLE)가 바뀌기 전에 만든 요약은 지워서 새 말투로 다시 받게 한다. 지운 게 있으면 True."""
    changed = False
    for patch in notes["patches"]:
        for post in patch["posts"]:
            if post.get("sv", 1) == AI_STYLE:
                continue
            mine = [s for s in patch["sections"] if s["p"] == post["id"]]
            if post.get("overall") or post.get("ai") or any("s" in s for s in mine):
                for s in mine:
                    s.pop("s", None)
                    s.pop("d", None)
                for key in ("overall", "ai", "tries", "model"):
                    post.pop(key, None)
                print(f"AI 요약: 말투가 바뀌어서 다시 써요 — {post['title']}")
            post["sv"] = AI_STYLE
            changed = True
    return changed


def summarize_pending(notes, state, api_key):
    """아직 요약이 없는 글을 최신 글부터 요약한다 (한 번 실행에 요청 AI_REQUESTS_PER_RUN번까지, 글마다 AI_MAX_TRIES번까지 재시도)."""
    changed = reset_old_style(notes)
    pending = [(patch, post) for patch in notes["patches"] for post in patch["posts"]
               if post.get("ai") not in ("ok", "skip") and post.get("tries", 0) < AI_MAX_TRIES]
    if not pending:
        return changed
    wait = state.get("gemini_wait", 0) - time.time()
    if wait > 0:
        print(f"AI 요약: 쉬는 중 (약 {int(wait // 60) + 1}분 뒤에 다시 시도, 남은 글 {len(pending)}개)")
        return changed
    pending.sort(key=lambda pp: pp[1]["date"], reverse=True)
    used, started = 0, time.time()
    for patch, post in pending:
        if used >= AI_REQUESTS_PER_RUN or time.time() - started > AI_TIME_BUDGET:
            print(f"AI 요약: 이번 실행은 여기까지 (요청 {used}번). 남은 글은 다음 실행 때 이어서 해요.")
            break
        if used:
            time.sleep(5)
        try:
            used += max(1, summarize_post(patch, post, state, api_key))
            state.pop("gemini_wait", None)
            changed = True
            print(f"AI 요약 완료: {post['title']} ({post.get('model', '')})")
        except GeminiUnavailable as e:
            state["gemini_wait"] = int(time.time()) + e.wait
            print(f"[경고] AI 요약을 잠시 쉬어요 ({e.wait // 60}분 뒤에 다시 시도, 원문 정리는 그대로 보여요): {e}")
            break
        except Exception as e:
            used += 1
            changed = True
            post["ai"] = "fail"
            post["tries"] = post.get("tries", 0) + 1
            post["err"] = _clip(str(e), 160)  # 왜 실패했는지 (patchnotes.json에서 바로 볼 수 있게)
            left = AI_MAX_TRIES - post["tries"]
            print(f"[경고] AI 요약 실패: {post['title']} — {e}" + (f" (다음 실행 때 다시, {left}번 남음)" if left > 0 else " (그만 시도해요. 원문 정리는 그대로 보여요)"))
    return changed


def gemini_status(state):
    """--check 용: 키가 맞는지, 어떤 모델을 쓸지 (요약 요청은 보내지 않음)."""
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        return "AI 요약(Gemini): 꺼짐 (GEMINI_API_KEY 없음) — /패치노트는 원문 정리만 보여 줘요"
    try:
        gemini_request("models?pageSize=1", api_key, timeout=30)
    except Exception as e:
        return f"AI 요약(Gemini): 키 확인 실패 — {e}"
    models = gemini_models(api_key, state)
    return f"AI 요약(Gemini): 키 정상. 쓸 모델 후보: {', '.join(models[:4])}"


# ---------------------------------------------------------------- 유튜브


_CHANNEL_ID_RE = re.compile(r"^UC[\w-]{22}$")


def resolve_channel_id(spec, cache):
    """채널 주소/@핸들/채널 ID → UC로 시작하는 채널 ID. 찾은 값은 cache(state)에 저장."""
    spec = spec.strip()
    if _CHANNEL_ID_RE.match(spec):
        return spec
    m = re.search(r"/channel/(UC[\w-]{22})", spec)
    if m:
        return m.group(1)
    key = re.sub(r"/(?:featured|videos|shorts|streams|about)/?$", "", spec.rstrip("/"))
    if key in cache:
        return cache[key]

    if key.startswith("http"):
        url = key
    else:
        url = "https://www.youtube.com/" + (key if key.startswith("@") else "@" + key)
    page = http_get(url).decode("utf-8", "replace")
    for pattern in (
        r'<link rel="canonical" href="https://www\.youtube\.com/channel/(UC[\w-]{22})"',
        r'"externalId":"(UC[\w-]{22})"',
        r'<meta itemprop="(?:channelId|identifier)" content="(UC[\w-]{22})"',
    ):
        m = re.search(pattern, page)
        if m:
            cache[key] = m.group(1)
            return m.group(1)
    raise RuntimeError("채널 ID를 찾지 못했어요. 채널 주소를 다시 확인하거나 UC로 시작하는 채널 ID를 넣어 주세요.")


def parse_youtube_feed(xml_bytes):
    root = ET.fromstring(xml_bytes)
    channel = root.findtext("a:title", default="", namespaces=NS)
    videos = []
    for e in root.findall("a:entry", NS):
        vid = e.findtext("yt:videoId", default="", namespaces=NS)
        if not vid:
            continue
        title = e.findtext("a:title", default="", namespaces=NS)
        link = e.find("a:link[@rel='alternate']", NS)
        href = link.get("href") if link is not None else watch_url(vid)
        videos.append({
            "id": vid,
            "title": title,
            "description": e.findtext("media:group/media:description", default="", namespaces=NS),
            "url": href,
            "published": e.findtext("a:published", default="", namespaces=NS),
            "channel": e.findtext("a:author/a:name", default=channel, namespaces=NS) or channel,
            "is_short": "/shorts/" in href or "#shorts" in title.lower(),
        })
    return sorted(videos, key=lambda v: v["published"])


def innertube(endpoint, body):
    req = urllib.request.Request(
        INNERTUBE_URL.format(endpoint),
        data=json.dumps({"context": {"client": INNERTUBE_CLIENT}, **body}).encode("utf-8"),
        method="POST",
        headers={"Content-Type": "application/json", "User-Agent": BROWSER_UA, "Accept-Language": "ko-KR,ko;q=0.9"},
    )
    with urllib.request.urlopen(req, timeout=20) as resp:
        return resp.read().decode("utf-8")


def _to_utc_iso(s):
    try:
        dt = datetime.fromisoformat((s or "").replace("Z", "+00:00"))
    except (TypeError, ValueError):
        return ""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat()


def fetch_videos_fallback(channel_id, limit=15):
    """RSS가 고장 났을 때: 채널 업로드 목록 + 영상 정보(YouTube 내부 API)로 RSS와 같은 모양의 목록을 만든다."""
    page = innertube("browse", {"browseId": "VLUU" + channel_id[2:]})
    ids = []
    for pattern in (r'"contentId":"([\w-]{11})","contentType":"LOCKUP_CONTENT_TYPE_VIDEO"', r'"videoId":"([\w-]{11})"'):
        for vid in re.findall(pattern, page):
            if vid not in ids:
                ids.append(vid)
            if len(ids) >= limit:
                break
        if ids:
            break
    videos = []
    for vid in ids:
        try:
            pj = json.loads(innertube("player", {"videoId": vid}))
        except Exception as e:
            print(f"[경고] 영상 정보 실패 {vid}: {e}")
            continue
        d = pj.get("videoDetails") or {}
        mf = (pj.get("microformat") or {}).get("playerMicroformatRenderer") or {}
        if d.get("channelId") != channel_id:
            continue
        short = "/shorts/" in (mf.get("canonicalUrl") or "")
        videos.append({
            "id": vid,
            "title": d.get("title", ""),
            "description": d.get("shortDescription", ""),
            "url": f"https://www.youtube.com/shorts/{vid}" if short else watch_url(vid),
            "published": _to_utc_iso(mf.get("publishDate") or mf.get("uploadDate") or ""),
            "channel": d.get("author") or mf.get("ownerChannelName") or "",
            "is_short": short,
        })
    if not videos:
        raise RuntimeError("예비 경로로도 영상 정보를 못 가져왔어요")
    return sorted(videos, key=lambda v: v["published"])


def _worker_video(v):
    """Worker(/coupons.json)의 영상 → RSS와 같은 모양."""
    return {
        "id": v["id"],
        "title": v.get("title") or "",
        "description": v.get("description") or "",
        "url": v.get("url") or watch_url(v["id"]),
        "published": _to_utc_iso(v.get("published") or ""),
        "channel": v.get("author") or "",
        "is_short": bool(v.get("isShort")),
    }


def worker_videos(info, channel_id):
    """명령어 봇(Worker)이 YouTube에서 직접 확인한 새 영상 (GitHub에서 YouTube가 막힐 때 대신 씀)."""
    if not info or info.get("channel") != channel_id:
        return []
    return sorted((_worker_video(v) for v in info.get("videos") or [] if isinstance(v, dict) and v.get("id")),
                  key=lambda v: v["published"])


def fetch_videos(channel_id, worker=None):
    try:
        return parse_youtube_feed(http_get(YOUTUBE_FEED_URL.format(channel_id), retries=2))
    except Exception as e:  # YouTube RSS는 몇 시간씩 404가 나는 일이 잦음
        if worker:
            print(f"[경고] 유튜브 RSS 실패 ({e}) → 명령어 봇(Worker)이 확인한 영상 {len(worker)}개로 대신")
            return worker
        key = os.environ.get("YOUTUBE_API_KEY", "").strip()
        if key:
            try:
                videos = fetch_videos_api(channel_id, key)
                print(f"[경고] 유튜브 RSS 실패 ({e}) → YouTube Data API로 확인")
                return videos
            except Exception as e2:
                print(f"[경고] YouTube Data API도 실패: {e2}")
        print(f"[경고] 유튜브 RSS 실패 ({e}) → 예비 경로로 확인")
        return fetch_videos_fallback(channel_id)


# ---------------------------------------------------------------- YouTube Data API (선택: YOUTUBE_API_KEY)
YOUTUBE_API = "https://www.googleapis.com/youtube/v3/{}"
YT_FULL_SCAN_DAYS = 7  # 채널 전체 훑기 주기 (일). 판정 규칙이 바뀌면 바로
YT_SCAN_MAX_PAGES = 80  # 50개씩 × 80쪽 = 영상 4,000개까지


class YouTubeAPIError(RuntimeError):
    pass


def yt_api(path, key, **params):
    params["key"] = key
    url = YOUTUBE_API.format(path) + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", "replace")
        try:
            err = json.loads(body).get("error") or {}
            reason = ((err.get("errors") or [{}])[0].get("reason")) or err.get("status") or ""
            msg = err.get("message") or body[:200]
        except ValueError:
            reason, msg = "", body[:200]
        hint = {
            "keyInvalid": "키가 틀렸어요",
            "API_KEY_INVALID": "키가 틀렸어요",
            "accessNotConfigured": "그 키의 Google Cloud 프로젝트에서 YouTube Data API v3를 '사용'으로 켜 주세요",
            "SERVICE_DISABLED": "그 키의 Google Cloud 프로젝트에서 YouTube Data API v3를 '사용'으로 켜 주세요",
            "quotaExceeded": "오늘 무료 사용량을 다 썼어요 (한국 시간 오후 4~5시쯤 초기화)",
            "API_KEY_SERVICE_BLOCKED": "키의 'API 제한사항'에 YouTube Data API v3가 빠져 있어요",
            "forbidden": "키의 'API 제한사항'에 YouTube Data API v3가 빠져 있어요",
        }.get(reason, "")
        raise YouTubeAPIError(f"YouTube API HTTP {e.code} {reason}{' — ' + hint if hint else ''} ({_clip(' '.join(msg.split()), 160)})") from None
    except (urllib.error.URLError, TimeoutError) as e:
        raise YouTubeAPIError(f"YouTube API 연결 실패: {e}") from None


def _iso_duration_seconds(d):
    m = re.fullmatch(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", d or "")
    if not m:
        return None
    days, h, mi, sec = (int(x or 0) for x in m.groups())
    return ((days * 24 + h) * 60 + mi) * 60 + sec


def yt_api_uploads(cid, key, max_pages=YT_SCAN_MAX_PAGES):
    """채널에 올라온 영상 전부 (최신부터). 50개당 할당량 1."""
    out, token = [], None
    for _ in range(max_pages):
        params = {"part": "snippet,contentDetails", "playlistId": "UU" + cid[2:], "maxResults": 50}
        if token:
            params["pageToken"] = token
        j = yt_api("playlistItems", key, **params)
        for it in j.get("items", []):
            sn, cd = it.get("snippet") or {}, it.get("contentDetails") or {}
            vid = cd.get("videoId") or (sn.get("resourceId") or {}).get("videoId")
            if not vid or sn.get("title") in ("Private video", "Deleted video"):
                continue
            out.append({
                "id": vid,
                "title": sn.get("title", ""),
                "description": sn.get("description", ""),
                "published": _to_utc_iso(cd.get("videoPublishedAt") or sn.get("publishedAt") or ""),
                "channel": sn.get("videoOwnerChannelTitle") or sn.get("channelTitle") or "",
            })
        token = j.get("nextPageToken")
        if not token:
            break
    return out


def yt_api_mark_shorts(videos, key):
    """영상 길이로 쇼츠인지 정함 (1분 이하 = 쇼츠). 50개당 할당량 1."""
    for i in range(0, len(videos), 50):
        chunk = videos[i:i + 50]
        j = yt_api("videos", key, part="contentDetails", id=",".join(v["id"] for v in chunk), maxResults=50)
        secs = {it["id"]: _iso_duration_seconds((it.get("contentDetails") or {}).get("duration")) for it in j.get("items", [])}
        for v in chunk:
            n = secs.get(v["id"])
            v["is_short"] = n is not None and 0 < n <= 60
            v["url"] = f"https://www.youtube.com/shorts/{v['id']}" if v["is_short"] else watch_url(v["id"])
    return videos


def fetch_videos_api(cid, key, limit=15):
    """RSS가 고장 났을 때: YouTube Data API로 최근 영상 (할당량 2)."""
    j = yt_api("playlistItems", key, part="snippet,contentDetails", playlistId="UU" + cid[2:], maxResults=limit)
    videos = []
    for it in j.get("items", []):
        sn, cd = it.get("snippet") or {}, it.get("contentDetails") or {}
        vid = cd.get("videoId")
        if vid and sn.get("title") not in ("Private video", "Deleted video"):
            videos.append({"id": vid, "title": sn.get("title", ""), "description": sn.get("description", ""),
                           "published": _to_utc_iso(cd.get("videoPublishedAt") or sn.get("publishedAt") or ""),
                           "channel": sn.get("videoOwnerChannelTitle") or sn.get("channelTitle") or ""})
    if not videos:
        raise YouTubeAPIError("YouTube API에서 영상을 못 받았어요")
    return sorted(yt_api_mark_shorts(videos, key), key=lambda v: v["published"])


def run_youtube_scan(state, data, cfg, mode="normal"):
    """YOUTUBE_API_KEY가 있으면 채널 전체를 훑어서 빠진 스킨 영상을 /스킨 모음에 채운다.
    처음 한 번, 스킨 판정 규칙(SKIN_RULES_VERSION)이 바뀌었을 때, 그리고 YT_FULL_SCAN_DAYS일마다."""
    key = os.environ.get("YOUTUBE_API_KEY", "").strip()
    scan = state.get("yt_api_scan") or {}
    if not key:
        if mode == "check":
            print("── 유튜브 전체 훑기: YOUTUBE_API_KEY가 없어서 안 함")
        return False
    now = time.time()
    due = scan.get("rules") != SKIN_RULES_VERSION or now - scan.get("at", 0) > YT_FULL_SCAN_DAYS * DAY
    if mode == "check":
        try:
            yt_api("playlistItems", key, part="id", playlistId="UU" + resolve_channel_id(cfg["channels"][0], state["yt_ids"])[2:], maxResults=1)
            ok = "키 정상"
        except Exception as e:
            ok = f"키 확인 실패: {e}"
        last = datetime.fromtimestamp(scan["at"], KST).strftime("%m-%d %H:%M") if scan.get("at") else "아직 안 함"
        print(f"── 유튜브 전체 훑기 (YouTube Data API): {ok} / 마지막: {last}"
              + (f" (영상 {scan.get('videos')}개, 스킨 {scan.get('added')}개 추가)" if scan.get("at") else "")
              + (" / 다음 실행 때 훑음" if due else ""))
        return False
    if mode != "normal" or not due:
        return False
    if now - scan.get("tried", 0) < 3600:  # 실패했으면 1시간 뒤에 다시
        return False
    state["yt_api_scan"] = dict(scan, tried=int(now))
    total, added = 0, []
    try:
        have = {s["id"] for s in data["skins"]}
        for spec in cfg["channels"]:
            cid = resolve_channel_id(spec, state["yt_ids"])
            videos = yt_api_uploads(cid, key)
            total += len(videos)
            found = [v for v in videos if is_skin_video(v["title"], v["description"])
                     and not (cfg["yt_exclude"] and contains_any(v["title"], cfg["yt_exclude"]))]
            new = yt_api_mark_shorts([v for v in found if f"yt:{v['id']}" not in have], key)
            for v in new:
                _learn(data, v["title"])
                _upsert(data["skins"], "id", {
                    "id": f"yt:{v['id']}", "title": v["title"], "url": v["url"], "date": _iso_ts(v["published"]),
                    "source": "youtube", "kind": "쇼츠" if v["is_short"] else "영상", "text": _clip(v["description"], 300),
                })
                added.append(v)
            print(f"유튜브 전체 훑기: {videos[0]['channel'] if videos else spec} 영상 {len(videos)}개 중 스킨 {len(found)}개, 새로 넣은 것 {len(new)}개")
    except YouTubeAPIError as e:
        print(f"[경고] 유튜브 전체 훑기 실패 (1시간 뒤 다시): {e}")
        return False
    for v in sorted(added, key=lambda x: x["published"])[-30:]:
        print(f"  + {v['published'][:10]} {v['title']}")
    state["yt_api_scan"] = {"rules": SKIN_RULES_VERSION, "at": int(now), "videos": total, "added": len(added)}
    return bool(added)


def decide_video(video, cfg):
    if video["is_short"] and not cfg["shorts"]:
        return False, "쇼츠 제외"
    ex = contains_any(video["title"], cfg["yt_exclude"]) if cfg["yt_exclude"] else None
    if ex:
        return False, f"제외 단어 '{ex}'"
    kw = contains_any(video["title"] + "\n" + video.get("description", ""), cfg["yt_keywords"]) if cfg["yt_keywords"] else None
    if kw:
        return True, "키워드 " + ("전체" if kw is True else f"'{kw}'")
    return False, "해당 없음"


def video_route(video, coupons, cfg):
    """유튜브 영상을 어느 채널로: 쿠폰이 있으면 유튜브 채널(모두가 봐야 하니까), 스킨 영상이면 스킨 채널, 나머지는 유튜브 채널."""
    if coupons:
        return "video"
    excluded = contains_any(video["title"], cfg["yt_exclude"]) if cfg.get("yt_exclude") else None
    return "skin" if not excluded and is_skin_video(video["title"], video.get("description", "")) else "video"


def video_payload(video, coupons=None, mention="", skin=False):
    kind = "쇼츠가" if video["is_short"] else "영상이"
    intro = say("skin_video" if skin and not coupons else "video", video["id"],
                channel=_clip(video["channel"] or "이터널 리턴", 80), kind=kind)
    head = f"{intro}\n{_clip(video['title'], 300)}\n{video['url']}"
    if not coupons:
        return {"content": head, "allowed_mentions": {"parse": []}}
    codes = ", ".join(f"`{c['code']}`" for c in coupons)
    return {
        "content": f"{mention} {say('coupon', coupons[0]['code'], codes=codes)}".strip() + "\n" + head,
        "embeds": [coupon_embed(coupons)],
        "allowed_mentions": {"parse": ["everyone", "roles"]} if mention else {"parse": []},
    }


def video_coupons(video, seen_codes=()):
    return [c for c in extract_coupons(video.get("description", "")) if c["code"] not in seen_codes]


def run_youtube(state, deliver, cfg, mode="normal", data=None, notify=True, info=None):
    """채널 하나가 실패해도 나머지는 계속한다.
    notify=False: 유튜브는 Worker가 따로 보내는 중 → 여기서는 기록과 모음 데이터만 (보내지 않음).
    notify=None: Worker가 응답이 없음 → 모음 데이터만 채우고 기록은 보류 (계속 응답이 없으면 여기서 보내야 하니까)."""
    tracker = SendTracker("유튜브 영상")
    for spec in cfg["channels"]:
        try:
            cid = resolve_channel_id(spec, state["yt_ids"])
            wv = worker_videos(info, cid)
            videos = fetch_videos(cid, wv) if wv else fetch_videos(cid)
            if data is not None:
                collect_youtube(data, videos, cfg)
        except Exception as e:  # 유튜브 RSS는 가끔 일시적으로 실패함 → 다음 실행 때 다시 시도
            print(f"[경고] 유튜브 {spec}: {e}")
            continue
        if not videos:
            print(f"유튜브 {spec}: 영상이 없어요.")
            continue
        name = videos[-1]["channel"]

        if mode == "check":
            print(f"── 유튜브 {name} (최근 {len(videos)}개)" + ("" if notify else "  ※ 전송은 명령어 봇(Worker)이 유튜브 채널로 함"))
            for v in videos:
                send, why = decide_video(v, cfg)
                cs = video_coupons(v)
                if cs:
                    send, why = True, "쿠폰 " + ", ".join(c["code"] for c in cs)
                kind = "쇼츠" if v["is_short"] else "영상"
                if send and video_route(v, cs, cfg) == "skin":
                    why += " → 스킨 채널"
                print(f"  {'✅ 보냄  ' if send else '⏭  건너뜀'} {v['published'][5:10]} [{kind}] {v['title']}   ({why})")
            continue

        if mode == "test":
            if not notify:
                print(f"유튜브 테스트 건너뜀: {name} 영상은 명령어 봇(Worker)이 유튜브 채널로 보내고 있어요.")
                continue
            picked = [v for v in videos if decide_video(v, cfg)[0]] or videos
            to = video_route(picked[-1], [], cfg)
            send_to(deliver, video_payload(picked[-1], skin=to == "skin"), to)
            print(f"유튜브 테스트 전송: {name} - {picked[-1]['title']}")
            continue

        seen = set(state["seen_videos"])
        if notify is None:
            print(f"유튜브 {name}: 명령어 봇(Worker)이 응답이 없어서 기록을 미뤘어요. 계속 그러면 여기서 대신 보내요.")
            continue
        if not notify:
            state["seen_videos"] += [v["id"] for v in videos if v["id"] not in seen]
            state["seen_codes"] += [c["code"] for v in videos for c in video_coupons(v, set(state["seen_codes"]))]
            if cid not in state["yt_ready"]:
                state["yt_ready"].append(cid)
            print(f"유튜브 {name}: 명령어 봇(Worker)이 보내는 중이라 기록만 했어요.")
            continue
        if cid not in state["yt_ready"]:
            # 이 채널은 처음: 지금 있는 영상은 기록만
            state["seen_videos"] += [v["id"] for v in videos if v["id"] not in seen]
            state["seen_codes"] += [c["code"] for v in videos for c in video_coupons(v)]
            state["yt_ready"].append(cid)
            print(f"유튜브 첫 확인: {name} 영상 {len(videos)}개는 기록만 했어요.")
            continue

        new = 0
        for v in videos:
            if v["id"] in seen:
                continue
            send, why = decide_video(v, cfg)
            coupons = video_coupons(v, set(state["seen_codes"]))
            if coupons:  # 쇼츠 설명에 쿠폰이 있으면 필터와 상관없이 보냄
                send, why = True, "쿠폰 " + ", ".join(c["code"] for c in coupons)
            to = video_route(v, coupons, cfg)
            published = _iso_ts(v["published"])
            if send and state.get("worker_youtube"):  # Worker 대신 보내는 중
                if published and time.time() - published > VIDEO_MAX_AGE:
                    send, why = False, "올라온 지 오래된 영상"
                elif already_posted(deliver, v["id"], to):
                    send, why = False, "이미 채널에 올라와 있음"
            if send:
                if not tracker.send(lambda: send_to(deliver, video_payload(v, coupons, cfg["mention"], skin=to == "skin"), to), v["title"]):
                    continue
                print(f"유튜브 전송: {name} - {v['title']} ({why}{' → 스킨 채널' if to == 'skin' else ''})")
                new += 1
                time.sleep(1)
            else:
                print(f"유튜브 건너뜀: {v['title']} ({why})")
            state["seen_codes"] += [c["code"] for c in coupons]
            state["seen_videos"].append(v["id"])
            seen.add(v["id"])
        if not new:
            print(f"유튜브 {name}: 보낼 새 영상 없음.")
    tracker.finish()


# ---------------------------------------------------------------- 명령어용 모음 데이터 (data.json)


# 'A ~ B', 'A부터 B까지', 'A - B' 같은 기간 표시
_RANGE_SEP = re.compile(r"[~∼〜～]|부터|\s[-–—]\s|[-–—](?=\s*20\d{2}\s*[./년-])")


def parse_expiry(text, posted_ts=None):
    """'2026.11.10(화) 23:59 (KST)까지', '10월 19일 05:00 (KST)까지', '~ 2026년 11월 26일(목) 점검 전까지',
    '2026년 12월 23일 점검 후 ~ 2027년 2월 18일 점검 전' 같은 기한 문장 → 마감 시각(유닉스).
    기간이면 끝나는 날. 시간이 없으면 그날 23:59, 끝나는 날을 못 읽으면 None."""
    if not text:
        return None
    posted = datetime.fromtimestamp(posted_ts, KST) if posted_ts else datetime.now(KST)
    tz = timezone.utc if re.search(r"\bUTC\b", text) else KST
    sep = _RANGE_SEP.search(text)
    if sep and "까지" not in text[:sep.start()]:
        start = _parse_date(text[:sep.start()], posted, tz)
        end = _parse_date(text[sep.end():], posted, tz, start)
    else:
        end = _parse_date(text, posted, tz)
    return int(end[0].timestamp()) if end else None


def _parse_date(text, posted, tz, start=None):
    """글에서 처음 나오는 날짜 → (시각, 연도가 적혀 있었는지). 없으면 None.
    start: 기간의 시작 (_parse_date 결과). 끝나는 쪽에 연도·월·날짜가 빠져 있으면 여기서 채움."""
    m = re.search(r"(20\d{2})\s*(?:[./-]|년)\s*(\d{1,2})\s*(?:[./-]|월)\s*(\d{1,2})", text)
    has_year = bool(m)
    if m:
        y, mo, d = map(int, m.groups())
    else:
        m = re.search(r"(\d{1,2})\s*월\s*(\d{1,2})\s*일", text) or re.search(r"(?<![\d.:])(\d{1,2})[./](\d{1,2})(?![\d.:])", text)
        if m:
            mo, d = map(int, m.groups())
            y = start[0].year if start and start[1] else posted.year
        elif start:
            # '11월 10일 ~ 15일' / '11월 10일 09:00 ~ 23:59'
            m = re.search(r"(?<!\d)(\d{1,2})\s*일(?!\s*(?:간|동안))", text)
            if not m and not re.match(r"\s*(?:오전|오후)?\s*\d{1,2}\s*(?::\d{2}|시)", text):
                return None
            y, mo, d = start[0].year, start[0].month, int(m.group(1)) if m else start[0].day
        else:
            return None
    rest = text[m.end():] if m else text
    t = re.search(r"(\d{1,2}):(\d{2})", rest)
    if t:
        hh, mm = int(t.group(1)), int(t.group(2))
    else:
        t = re.search(r"(오전|오후)?\s*(\d{1,2})\s*시", rest)  # '오전 5시까지'
        if t:
            hh, mm = int(t.group(2)) % 12 + (12 if t.group(1) == "오후" else 0), 0
            if not t.group(1) and int(t.group(2)) >= 12:
                hh = int(t.group(2))
        else:
            hh, mm = 23, 59
    try:
        dt = datetime(y, mo, d, min(hh, 23), min(mm, 59), tzinfo=tz)
        if not has_year:
            if start and start[1]:
                if dt.date() < start[0].date():
                    dt = dt.replace(year=dt.year + 1)  # '2026년 12월 23일 ~ 2월 18일'
            elif dt < posted - timedelta(days=7):
                dt = dt.replace(year=dt.year + 1)  # 12월 공지에 '1월 5일까지' 같은 경우
    except ValueError:
        return None
    if start and dt.date() < start[0].date() and start[1]:
        return None  # 끝나는 날이 시작보다 빠르면 잘못 읽은 것
    return dt, has_year or bool(start and start[1])


def refresh_expiry(data):
    """저장해 둔 쿠폰의 마감 시각을 기한 글(valid)에서 다시 계산 (읽는 규칙을 고치면 예전 쿠폰도 같이 고쳐지게)."""
    for c in data.get("coupons", []):
        if not c.get("valid") or not c.get("date"):  # 올린 날짜를 모르면 연도를 다시 추측하지 않음 (지난 쿠폰이 내년 것으로 되살아나지 않게)
            continue
        expires = parse_expiry(c["valid"], c.get("from") or c["date"])
        if expires != c.get("expires"):
            show = lambda t: f"{datetime.fromtimestamp(t, KST):%Y-%m-%d %H:%M}" if t else "모름"
            print(f"쿠폰 기한 고침: {c['code']}  {show(c.get('expires'))} → {show(expires)}")
            c["expires"] = expires


def _upsert(items, key_name, item, refresh=()):
    """같은 키가 있으면 빈 칸만 채우고, 없으면 추가. refresh에 적은 칸은 내용이 바뀌었으면 새 것으로 (공지가 수정된 경우)."""
    for old in items:
        if old.get(key_name) == item[key_name]:
            for k, v in item.items():
                if v not in (None, "", 0) and (old.get(k) in (None, "", 0) or k in refresh):
                    old[k] = v
            return old
    items.append(item)
    return item


def _upsert_coupon(coupons, item):
    """공지·영상에서 읽은 쿠폰. 같은 쿠폰이 이미 있으면 더 최근 글(또는 수정된 글)의 기한·보상으로 바꿈.
    from = 지금 적혀 있는 기한·보상을 가져온 글의 날짜."""
    old = next((c for c in coupons if c["code"] == item["code"]), None)
    if old is None:
        coupons.append(item)
        return item
    old = _upsert(coupons, "code", item)
    if old.get("source") == "manual" or (item.get("date") or 0) < (old.get("from") or old.get("date") or 0):
        return old
    if item.get("reward"):
        old["reward"] = item["reward"]
    if item.get("valid") and item["valid"] != old.get("valid"):
        print(f"쿠폰 기한이 바뀜: {item['code']}  {old.get('valid')} → {item['valid']}")
        old["valid"], old["expires"] = item["valid"], item["expires"]
    if (item.get("date") or 0) > (old.get("date") or 0):
        old["from"] = item["date"]
    return old


def _learn(data, title):
    extra = data.setdefault("chars_extra", [])
    for n in learn_characters(title):
        if n not in CHARACTERS and n not in extra:
            extra.append(n)


def collect_steam(data, items, patches=True):
    for i in items:
        title, raw, gid = i["title"], i.get("contents", ""), i["gid"]
        text = bbcode_to_text(raw)
        _learn(data, title)
        for c in extract_coupons(text):
            _upsert_coupon(data["coupons"], {
                "code": c["code"], "reward": c["reward"], "valid": c["valid"],
                "expires": parse_expiry(c["valid"], i["date"]),
                "date": i["date"], "title": title, "url": i["url"],
            })
        if "스킨" in title and not any(w in title for w in SKIN_NOTICE_EXCLUDE):
            _upsert(data["skins"], "id", {
                "id": f"steam:{gid}", "title": title, "url": i["url"], "date": i["date"],
                "source": "steam", "kind": "공지", "text": _clip(text, 300),
            }, refresh=("title", "text"))
        kind = "핫픽스" if "핫픽스" in title else "패치노트" if re.search(r"패치\s*노트", title) else None
        if kind and patches:  # 패치노트를 공식 홈페이지에서 받을 땐 collect_official이 채움
            _upsert(data["patches"], "id", {"id": gid, "title": title, "url": i["url"], "date": i["date"], "kind": kind}, refresh=("title",))
        for vid in youtube_ids_in(raw):
            _upsert(data["videos"], "id", {
                "id": vid, "title": title, "url": watch_url(vid), "date": i["date"], "kind": "영상", "source": "steam",
            })


def _iso_ts(s):
    try:
        return int(datetime.fromisoformat((s or "").replace("Z", "+00:00")).timestamp())
    except (TypeError, ValueError):
        return 0


def collect_youtube(data, videos, cfg):
    for v in videos:
        _learn(data, v["title"])
        kind = "쇼츠" if v["is_short"] else "영상"
        date = _iso_ts(v["published"])
        for c in video_coupons(v):
            _upsert_coupon(data["coupons"], {
                "code": c["code"], "reward": c["reward"], "valid": c["valid"],
                "expires": parse_expiry(c["valid"], date),
                "date": date, "title": v["title"], "url": v["url"],
            })
        if decide_video(v, cfg)[0]:
            entry = {"id": v["id"], "title": v["title"], "url": v["url"], "date": date, "kind": kind, "source": "youtube"}
            old = _upsert(data["videos"], "id", entry)
            if old.get("source") == "steam":  # Steam 공지 제목 대신 실제 영상 제목으로
                old.update(entry)
        excluded = contains_any(v["title"], cfg["yt_exclude"]) if cfg["yt_exclude"] else None
        if is_skin_video(v["title"], v.get("description", "")) and not excluded:
            _upsert(data["skins"], "id", {
                "id": f"yt:{v['id']}", "title": v["title"], "url": v["url"], "date": date,
                "source": "youtube", "kind": kind, "text": _clip(v.get("description", ""), 300),
            })
    if cfg["yt_exclude"]:  # 빼는 단어를 나중에 넣었으면 /영상 목록에 이미 들어간 것도 뺌
        data["videos"] = [v for v in data["videos"] if v.get("source") != "youtube" or not contains_any(v.get("title"), cfg["yt_exclude"])]


def load_data():
    data = json.loads(DATA_FILE.read_text(encoding="utf-8")) if DATA_FILE.exists() else {}
    for key in DATA_LIMITS:
        data.setdefault(key, [])
    data.setdefault("chars_extra", [])
    return data


def tag_characters(data):
    """스킨 항목마다 캐릭터 이름 붙이기 (제목에 있으면 제목 기준, 없으면 본문/설명에서)."""
    extra = data.setdefault("chars_extra", [])
    for s in data["skins"]:
        names = extract_characters(s.get("title"), extra)
        if not names:
            names = extract_characters(s.get("text"), extra, limit=2)
        s["chars"] = names


def _norm_name(name):
    return re.sub(r"[\s&·]+", "", name or "").lower()


def alias_map():
    """별명 → 캐릭터 이름 ('뎁마' → '데비&마를렌'). 명령어 봇의 /스킨 캐릭터 검색이 씀."""
    return {_norm_name(a): name for name, aliases in _CHAR_ALIASES.items() for a in aliases if _norm_name(a) != _norm_name(name)}


def save_data(data, state):
    """내용이 바뀌었을 때만 저장 (30분마다 쓸데없는 커밋 방지)."""
    tag_characters(data)
    out = {"season": state.get("season"), "chars_extra": data.get("chars_extra", []), "aliases": alias_map()}
    for key, limit in DATA_LIMITS.items():
        out[key] = sorted(data[key], key=lambda x: x.get("date") or 0, reverse=True)[:limit]
    old = json.loads(DATA_FILE.read_text(encoding="utf-8")) if DATA_FILE.exists() else {}
    old.pop("updated", None)
    if old == out:
        return False
    out = {"updated": int(time.time()), **out}
    DATA_FILE.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return True


# ---------------------------------------------------------------- 명령어 봇(Worker) 연동


def worker_base(url):
    url = (url or "").strip().rstrip("/")
    for tail in ("/coupons.json", "/youtube"):
        if url.endswith(tail):
            url = url[: -len(tail)]
    return url


def fetch_worker(cfg):
    """Worker의 /coupons.json → {"coupons": [직접 등록한 쿠폰], "youtube": 유튜브 알림 켜짐 여부}. 실패하면 None."""
    if not cfg["worker_url"]:
        return None
    try:
        info = json.loads(http_get(cfg["worker_url"] + "/coupons.json", retries=2))
        return info if isinstance(info, dict) else None
    except Exception as e:
        print(f"[경고] 명령어 봇(Worker) 확인 실패: {e}")
        return None


def merge_manual_coupons(data, manual):
    """/쿠폰추가 로 직접 등록한 쿠폰을 data.json 쿠폰 목록에 합침 (마감 알림용).
    Worker에서 지운 쿠폰은 여기서도 지움. 공지에서 모은 같은 코드가 있으면 빈 칸만 채움."""
    manual = [m for m in manual or [] if isinstance(m, dict) and re.fullmatch(r"[A-Za-z0-9]{4,30}", str(m.get("code", "")))]
    keep = {m["code"].upper() for m in manual}
    data["coupons"] = [c for c in data["coupons"] if c.get("source") != "manual" or c["code"].upper() in keep]
    for m in manual:
        entry = {
            "code": m["code"], "reward": m.get("reward"), "valid": m.get("valid"),
            "expires": int(m["expires"]) if m.get("expires") else None,
            "date": int(m.get("date") or time.time()), "title": "직접 등록", "url": None,
            "source": "manual", "by": m.get("by"),
        }
        old = next((c for c in data["coupons"] if c["code"].upper() == m["code"].upper()), None)
        if old is None:
            data["coupons"].append(entry)
        elif old.get("source") == "manual":
            old.clear()
            old.update(entry)
        else:
            for k in ("reward", "valid", "expires"):
                if entry[k] and not old.get(k):
                    old[k] = entry[k]
    return len(manual)


def worker_alive(info, now=None):
    """Worker가 응답하고, 유튜브를 맡고 있다면 실제로 확인도 하고 있는지."""
    if info is None:
        return False
    checked = info.get("checked") or 0  # 마지막으로 유튜브를 확인한 기록 (예전 worker.js에는 없음 → 살아 있다고 봄)
    return not (info.get("youtube") and checked and (now or time.time()) - checked > WORKER_STALE)


def youtube_notify(cfg, info, state):
    """여기(GitHub 봇)서 유튜브 알림을 보낼지. auto면 Worker가 유튜브를 맡고 있을 땐 안 보냄.
    None = Worker가 응답이 없어서 보류. WORKER_DOWN_AFTER번 연속이면 True(여기서 대신 보냄)."""
    mode = cfg["yt_notify"]
    if mode in ("off", "false", "0", "no"):
        return False
    if mode in ("on", "true", "1", "yes") or not cfg["worker_url"]:
        state.pop("worker_youtube", None)
        return True
    if worker_alive(info):
        state["worker_youtube"] = bool(info.get("youtube"))
        state.pop("worker_fail", None)
        return not state["worker_youtube"]
    if not state.get("worker_youtube"):
        return True
    state["worker_fail"] = state.get("worker_fail", 0) + 1
    if state["worker_fail"] < WORKER_DOWN_AFTER:
        return None
    print(f"[경고] 명령어 봇(Worker)이 {state['worker_fail']}번 연속 응답이 없어서 유튜브 알림을 여기서 대신 보내요. Cloudflare를 확인해 주세요.")
    return True


def run_handoff(state, info, deliver, cfg, mode="normal"):
    """Worker가 디스코드 전송에 30분 넘게 실패해서 넘긴 유튜브 영상을 여기서 대신 보냄.
    (디스코드가 Cloudflare 서버 IP를 잠시 막는 일이 있음. GitHub 서버에서는 보통 됨)"""
    done = set(state["handoff_sent"])
    todo = [v for v in (info or {}).get("unsent") or [] if isinstance(v, dict) and v.get("id") and v["id"] not in done]
    if mode == "check":
        for v in todo:
            print(f"  📮 Worker 대신 보낼 영상: {v.get('title')} ({v['id']})")
        return
    if mode == "test":
        return
    tracker = SendTracker("Worker가 넘긴 영상")
    for v in todo:
        video = _worker_video(v)
        coupons = video_coupons(video)
        to = v.get("target") if v.get("target") in ("skin", "video") else video_route(video, coupons, cfg)
        if not tracker.send(lambda: send_to(deliver, video_payload(video, coupons, cfg["mention"], skin=to == "skin"), to), video["title"]):
            continue
        state["handoff_sent"].append(v["id"])
        state["seen_codes"] += [c["code"] for c in coupons]
        print(f"유튜브 대신 전송 (Worker가 못 보낸 영상): {video['title']}")
        time.sleep(1)
    tracker.finish()


# ---------------------------------------------------------------- 쿠폰 마감 알림


def due_reminders(state, data, hours, now=None):
    """마감까지 hours 시간 이내로 남았고 아직 안 알린 쿠폰.
    처음부터 마감이 코앞인 쿠폰(공지 후 hours×1.5 시간 안에 끝나는 것)은 새 쿠폰 알림과 겹치니 뺌."""
    if hours <= 0:
        return []
    now = now or time.time()
    done = set(state["reminded"])
    due = [
        c for c in data.get("coupons", [])
        if c.get("expires") and now < c["expires"] <= now + hours * 3600
        and (c["code"] not in done or (c.get("reminded_for") and c["expires"] - c["reminded_for"] >= DAY))  # 기한이 늘어났으면 다시 알림
        and c["expires"] - (c.get("date") or 0) > hours * 3600 * 1.5
    ]
    return sorted(due, key=lambda c: c["expires"])


def group_by_deadline(coupons):
    """마감 시각이 똑같은 쿠폰끼리 묶음 (멘션이 한 번만 가게). 한 글에 REMIND_PER_POST개까지."""
    groups = {}
    for c in coupons:
        groups.setdefault(c["expires"], []).append(c)
    return [g[i:i + REMIND_PER_POST] for g in groups.values() for i in range(0, len(g), REMIND_PER_POST)]


def reminder_payload(coupons, mention="", now=None):
    """마감 시각이 같은 쿠폰들(1개 이상)의 마감 알림 글 하나."""
    now = now or time.time()
    expires = coupons[0]["expires"]
    left = max(1, round((expires - now) / 3600))
    many = len(coupons) > 1
    deadline = f"**마감** <t:{expires}:f> (<t:{expires}:R>)"
    lines = []
    for c in coupons:
        lines.append(f"```\n{c['code']}\n```")
        if c.get("reward"):
            lines.append(f"**보상** {_clip(c['reward'], 250) if many else c['reward']}")
        if not many:
            lines.append(deadline)
        if c.get("url"):
            lines.append(f"[{'영상 보기' if 'youtu' in c['url'] else '공지 보기'}]({c['url']})")
    if many:
        lines += ["", deadline]  # 다 같은 기한이라 맨 아래에 한 번만
    lines.append(say("redeem"))
    line = say("remind", "".join(c["code"] for c in coupons), code=", ".join(f"`{c['code']}`" for c in coupons), hours=left)
    return {
        "content": f"{mention} {line}".strip(),
        "embeds": [{"title": say("remind_title"), "description": "\n".join(lines), "color": COLOR_COUPON}],
        "allowed_mentions": {"parse": ["everyone", "roles"]} if mention else {"parse": []},
    }


def run_coupon_reminders(state, data, deliver, cfg, mode="normal", now=None):
    due = due_reminders(state, data, cfg["remind_hours"], now)
    if mode == "check":
        print(f"── 쿠폰 마감 알림 ({cfg['remind_hours']}시간 전)")
        for c in due:
            print(f"  ⏰ 보낼 예정  {c['code']}  (마감 {datetime.fromtimestamp(c['expires'], KST):%m-%d %H:%M})")
        if not due:
            print("  마감이 임박한 쿠폰 없음")
        return
    if mode == "test":
        return
    tracker = SendTracker("쿠폰 마감 알림")
    for group in group_by_deadline(due):  # 기한이 똑같은 쿠폰은 한 글로
        codes = ", ".join(c["code"] for c in group)
        if not tracker.send(lambda: deliver(reminder_payload(group, cfg["mention"], now)), codes):
            continue
        for c in group:
            state["reminded"].append(c["code"])
            c["reminded_for"] = c["expires"]
        print(f"쿠폰 마감 알림: {codes}")
        time.sleep(1)
    tracker.finish()


# ---------------------------------------------------------------- 보내기 / 기록


def bot_profile(token):
    """디스코드 개발자 포털 → Bot 탭의 이름·프로필 사진. 웹후크 글도 이걸로 보내서 모든 채널을 봇 프로필 하나로 통일."""
    if not token:
        return {}
    req = urllib.request.Request(
        "https://discord.com/api/v10/users/@me",
        headers={"Authorization": f"Bot {token}", "User-Agent": DISCORD_USER_AGENT},
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            user = json.loads(resp.read().decode("utf-8"))
    except Exception as e:
        print(f"[경고] 봇 프로필을 못 읽어서 웹후크 기본 이름·사진으로 보내요: {e}")
        return {}
    return profile_from_user(user)


def profile_from_user(user):
    out = {}
    name = (user.get("global_name") or user.get("username") or "").strip()
    # 웹후크 이름에는 'discord', 'clyde'가 들어가면 디스코드가 거절함 → 그땐 이름은 웹후크 것 그대로
    if 1 <= len(name) <= 80 and not re.search(r"discord|clyde", name, re.I):
        out["username"] = name
    uid, avatar = user.get("id"), user.get("avatar")
    if uid and avatar:
        out["avatar_url"] = f"https://cdn.discordapp.com/avatars/{uid}/{avatar}.{'gif' if avatar.startswith('a_') else 'png'}?size=256"
    elif uid:
        out["avatar_url"] = f"https://cdn.discordapp.com/embed/avatars/{(int(uid) >> 22) % 6}.png"
    return out


def target_for(channel_id, token, webhook):
    """봇 계정으로 채널에 올리기(채널 ID + 봇 토큰)가 우선, 없으면 웹후크."""
    if channel_id and token:
        return ("bot", channel_id, token)
    if webhook:
        return ("webhook", webhook)
    return None


class DiscordRejected(RuntimeError):
    """디스코드가 글 내용을 거절함 (HTTP 400/413). 그대로 다시 보내면 계속 거절당함."""


def plain_payload(payload):
    """카드(임베드)를 빼고 글자와 링크만 남긴 글. 카드 내용이 거절당했을 때 씀."""
    lines = [payload.get("content") or ""]
    for e in payload.get("embeds") or []:
        lines += [f"**{e['title']}**" if e.get("title") else "", e["url"] if str(e.get("url") or "").startswith("http") else ""]
        if "```" in (e.get("description") or ""):  # 쿠폰 코드는 빠지면 안 됨
            lines.append(e["description"])
    return {"content": _clip("\n".join(x for x in lines if x) or "새 소식", 1900), "allowed_mentions": payload.get("allowed_mentions") or {"parse": []}}


def already_posted(deliver, video_id, to):
    """그 영상을 봇이 이미 채널에 올렸는지 (최근 글 50개에서 찾음). 확인할 수 없으면 False."""
    check = getattr(deliver, "posted", None)
    return bool(check and check(video_id, to))


class Outbox:
    """소식 종류별로 보낼 채널을 고름. 전용 채널이 없으면: skin → video → main, patch → main."""

    FALLBACK = {"skin": "video", "video": "main", "patch": "main"}
    NAMES = {"main": "알림 채널", "patch": "패치 채널", "video": "유튜브 채널", "skin": "스킨 영상 채널"}

    def __init__(self, targets, dry_run=False, profile=None):
        self.targets = targets
        self.dry_run = dry_run
        self.profile = profile or {}
        self._recent = {}

    def posted(self, video_id, to):
        target = self.targets.get(self.resolve(to))
        if not target or target[0] != "bot":
            return False
        if target[1] not in self._recent:
            try:
                self._recent[target[1]] = recent_bot_posts(target[1], target[2])
            except Exception as e:
                print(f"[경고] 채널의 최근 글을 못 읽었어요: {e}")
                self._recent[target[1]] = ""
        return video_id in self._recent[target[1]]

    def resolve(self, to):
        while to != "main" and not self.targets.get(to):
            to = self.FALLBACK.get(to, "main")
        return to

    def route(self, payload, to="main"):
        to = self.resolve(to)
        if self.dry_run:
            print(f"[{self.NAMES.get(to, to)}] " + json.dumps(payload, ensure_ascii=False, indent=2))
        else:
            try:
                send_discord(self.targets[to], payload, self.profile)
            except DiscordRejected as e:
                print(f"[경고] 디스코드가 글을 거절해서 글자와 링크만 보내요: {e}")
                try:
                    send_discord(self.targets[to], plain_payload(payload), self.profile)
                except DiscordRejected as e2:  # 이래도 거절이면 몇 번을 보내도 안 되니 넘어감 (계속 붙잡고 있지 않게)
                    print(f"[오류] 글자와 링크만으로도 거절당해서 이 소식은 건너뛰어요: {e2}")

    def __call__(self, payload):
        self.route(payload, "main")


def recent_bot_posts(channel_id, token):
    """채널의 최근 글 50개 중 봇이 올린 것 (영상 ID가 들어 있는지 보는 용도)."""
    req = urllib.request.Request(
        f"https://discord.com/api/v10/channels/{channel_id}/messages?limit=50",
        headers={"Authorization": f"Bot {token}", "User-Agent": DISCORD_USER_AGENT},
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        posts = json.loads(resp.read().decode("utf-8"))
    return json.dumps([m for m in posts if (m.get("author") or {}).get("bot")], ensure_ascii=False)


def send_discord(target, payload, profile=None):
    if target[0] == "bot":
        send_bot_message(target[1], target[2], payload)
    else:
        send_webhook(target[1], {**payload, **(profile or {})})


def send_bot_message(channel_id, token, payload):
    """봇 계정으로 채널에 글 올리기 (내가 디스코드에서 글 쓰는 것과 같은 방식)."""
    body = {k: v for k, v in payload.items() if k not in ("username", "avatar_url")}
    data = json.dumps(body).encode("utf-8")
    for _ in range(5):
        req = urllib.request.Request(
            f"https://discord.com/api/v10/channels/{channel_id}/messages",
            data=data,
            method="POST",
            headers={"Authorization": f"Bot {token}", "Content-Type": "application/json", "User-Agent": DISCORD_USER_AGENT},
        )
        try:
            with urllib.request.urlopen(req, timeout=20):
                return
        except urllib.error.HTTPError as e:
            raw = e.read()
            if e.code == 429:
                try:
                    wait = float(json.loads(raw or b"{}").get("retry_after", 1))
                except ValueError:
                    wait = 2.0
                time.sleep(min(wait, 30) + 0.5)
                continue
            hint = {
                401: "봇 토큰이 틀렸어요 (DISCORD_BOT_TOKEN).",
                403: "봇이 그 채널에 글을 쓸 수 없어요. 봇을 'bot' 권한으로 서버에 초대했는지, 채널 권한에서 봇에게 "
                     "채널 보기·메시지 보내기·링크 첨부가 허용돼 있는지 확인해 주세요.",
                404: "채널 ID가 틀렸어요.",
            }.get(e.code, "")
            kind = DiscordRejected if e.code in (400, 413) else RuntimeError
            raise kind(f"봇 메시지 전송 실패 (HTTP {e.code}) {hint} {raw[:200]!r}") from None
    raise RuntimeError("봇 메시지 전송 실패: 재시도 횟수 초과")


def send_webhook(url, payload):
    data = json.dumps(payload).encode("utf-8")
    for _ in range(5):
        req = urllib.request.Request(
            url,
            data=data,
            method="POST",
            headers={"Content-Type": "application/json", "User-Agent": DISCORD_USER_AGENT},
        )
        try:
            with urllib.request.urlopen(req, timeout=20):
                return
        except urllib.error.HTTPError as e:
            body = e.read()
            if e.code == 429:  # 너무 빨리 보냄 → 디스코드가 알려준 시간만큼 대기
                try:
                    wait = float(json.loads(body or b"{}").get("retry_after", 1))
                except ValueError:
                    wait = 2.0
                time.sleep(wait + 0.5)
                continue
            kind = DiscordRejected if e.code in (400, 413) else RuntimeError
            raise kind(f"웹훅 전송 실패 (HTTP {e.code}): {body[:300]!r}") from None
    raise RuntimeError("웹훅 전송 실패: 재시도 횟수 초과")


def load_state():
    state = json.loads(STATE_FILE.read_text(encoding="utf-8")) if STATE_FILE.exists() else {}
    state.setdefault("steam_ready", False)
    state.setdefault("steam_source", None)
    state.setdefault("season", {"num": 0, "since": 0})
    for key in ("seen_gids", "seen_codes", "seen_videos", "yt_ready", "reminded", "handoff_sent", "seen_official", "patch_sent"):
        state.setdefault(key, [])
    state.setdefault("official_ready", False)
    state.setdefault("official_fail", 0)
    state.setdefault("yt_ids", {})
    return state


def save_state(state):
    for key in ("seen_gids", "seen_codes", "seen_videos", "reminded", "handoff_sent", "seen_official", "patch_sent"):
        state[key] = list(dict.fromkeys(state[key]))[-MAX_SEEN:]
    STATE_FILE.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def load_config():
    channels_raw = setting("YOUTUBE_CHANNELS")
    try:
        remind = max(0, int(setting("COUPON_REMIND_HOURS")))
    except ValueError:
        remind = 24
    try:
        window = int(setting("SEASON_WINDOW_DAYS"))
    except ValueError:
        window = 21
    return {
        "mention": os.environ.get("MENTION", "").strip(),
        "steam_keywords": keyword_list("STEAM_KEYWORDS"),
        "steam_patch": keyword_list("STEAM_PATCH_KEYWORDS"),
        "steam_exclude": keyword_list("STEAM_EXCLUDE"),
        "window_days": window,
        "channels": [] if channels_raw.lower() in ("off", "none", "-") else _split_list(channels_raw),
        "yt_keywords": keyword_list("YOUTUBE_KEYWORDS"),
        "yt_exclude": exclude_list("YOUTUBE_EXCLUDE"),
        "shorts": setting("YOUTUBE_SHORTS").lower() not in ("off", "false", "0", "no"),
        "remind_hours": remind,
        "worker_url": worker_base(os.environ.get("WORKER_URL", "")),
        "yt_notify": setting("YOUTUBE_NOTIFY").lower(),
        "patch_source": "steam" if setting("PATCH_SOURCE").lower() in ("steam", "off", "none") else "official",
    }


# ---------------------------------------------------------------- 실행


def main(argv=None):
    ap = argparse.ArgumentParser(description="이터널 리턴 스킨·새 시즌·쿠폰 디스코드 알림")
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--check", action="store_true", help="보냄/건너뜀 목록만 출력")
    group.add_argument("--test", action="store_true", help="최신 패치노트 1개 + 필터를 통과하는 최신 공지 1개 + 영상 1개를 강제로 전송")
    group.add_argument("--summarize", action="store_true", help="알림은 안 보내고, 정리해 둔 패치노트의 AI 요약만")
    ap.add_argument("--dry-run", action="store_true", help="전송하지 않고 내용만 출력")
    args = ap.parse_args(argv)
    mode = "check" if args.check else "test" if args.test else "normal"
    if args.summarize:
        state = load_state()
        summarize_saved(state)
        save_state(state)
        return

    token = os.environ.get("DISCORD_BOT_TOKEN", "").strip()
    env = lambda name: os.environ.get(name, "").strip()
    targets = {
        "main": target_for(env("DISCORD_CHANNEL_ID"), token, env("DISCORD_WEBHOOK_URL")),
        "patch": target_for(env("DISCORD_PATCH_CHANNEL_ID"), token, env("PATCH_WEBHOOK_URL")),  # 패치노트·핫픽스·점검
        "video": target_for(env("DISCORD_VIDEO_CHANNEL_ID"), token, env("YOUTUBE_WEBHOOK_URL")),  # 유튜브 영상
        "skin": target_for(env("DISCORD_SKIN_CHANNEL_ID"), token, env("SKIN_WEBHOOK_URL")),  # 유튜브 스킨 영상
    }
    if not targets["main"] and not (args.dry_run or args.check):
        sys.exit("보낼 곳이 없어요. DISCORD_CHANNEL_ID + DISCORD_BOT_TOKEN(봇 계정으로 올리기) 또는 DISCORD_WEBHOOK_URL 을 넣어 주세요. "
                 "(--check, --dry-run 은 없이도 실행돼요)")
    cfg = load_config()
    # 웹후크로 보낼 때만: 개발자 포털 봇 이름·사진을 웹후크 글에도 똑같이
    uses_webhook = any(t and t[0] == "webhook" for t in targets.values())
    profile = bot_profile(token) if uses_webhook and not args.check else {}
    deliver = Outbox(targets, args.dry_run, profile)

    state = load_state()
    data = load_data()
    errors = []

    def step(name, fn, *a, **k):
        """한 단계가 실패해도 다음 단계는 계속. 실패는 모아 뒀다가 맨 끝에 실행 실패로 표시."""
        try:
            return fn(*a, **k)
        except Exception as e:
            errors.append(name)
            print(f"[오류] {name}: {e}")
            return None

    fetched = []  # 공식 홈페이지 패치노트 목록
    try:
        # 패치노트·핫픽스: 공식 홈페이지에서 (PATCH_SOURCE=steam 이면 예전처럼 Steam 공지에서)
        patch_mode = "steam"
        if cfg["patch_source"] == "official":
            official_ok = step("공식 홈페이지 패치노트", run_official, state, deliver, cfg, mode, data, fetched)
            patch_mode = ("official" if official_ok
                          else "fallback" if state["official_fail"] >= OFFICIAL_FALLBACK_AFTER else "defer")
            if patch_mode == "fallback":
                print("  → 공식 홈페이지가 계속 안 열려서, 그동안은 Steam 패치노트 공지로 대신 보내요.")
        step("Steam", run_steam, state, deliver, cfg, mode, data, patch_mode)
        info = fetch_worker(cfg)
        if info is not None:
            n = merge_manual_coupons(data, info.get("coupons"))
            if mode == "check":
                print(f"── 명령어 봇(Worker): 직접 등록 쿠폰 {n}개, 유튜브 알림 {'Worker가 보냄' if info.get('youtube') else '꺼짐'}")
        refresh_expiry(data)
        step("쿠폰 마감 알림", run_coupon_reminders, state, data, deliver, cfg, mode)
        if cfg["channels"]:
            step("유튜브", run_youtube, state, deliver, cfg, mode, data, notify=youtube_notify(cfg, info, state), info=info)
            try:
                run_youtube_scan(state, data, cfg, mode)
            except Exception as e:
                print(f"[경고] 유튜브 전체 훑기: {e}")
        if info is not None:
            step("Worker가 넘긴 영상", run_handoff, state, info, deliver, cfg, mode)
        if fetched and mode == "normal":
            # /패치노트 명령어용 정리본. 오래 걸릴 수 있어서 알림을 다 보낸 뒤에 함 (실패해도 알림에는 영향 없음)
            if not args.dry_run:
                save_state(state)  # 요약하다 멈춰도 보낸 기록은 남게
            try:
                # 워크플로가 PATCHNOTE_AI=later를 주면 요약은 다음 단계(--summarize)에서
                update_patchnotes(fetched, state, data.get("chars_extra", []), ai=env("PATCHNOTE_AI").lower() != "later")
            except Exception as e:
                print(f"[경고] 패치노트 정리 실패: {e}")
    finally:
        if mode == "normal" and not args.dry_run:
            save_state(state)
            if save_data(data, state):
                print("data.json 갱신 (명령어 봇용 모음 데이터)")

    if errors:
        print("이번 실행에서 실패한 단계: " + ", ".join(errors))
        sys.exit(1)


if __name__ == "__main__":
    main()
